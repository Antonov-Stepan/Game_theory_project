import pandas as pd
import csv
import json
import os
from datetime import datetime
import numpy as np
import random

def load_csv_and_create_team_dict(csv_file_path=None):
    """
    Load a CSV file containing Premier League squad values and create a dictionary
    with team names as keys and squad values as values.
    
    Parameters:
    csv_file_path (str, optional): Path to the CSV file. If None, searches for the most recent file.
    
    Returns:
    dict: Dictionary with team names as keys and squad values as values
    pd.DataFrame: The loaded DataFrame for further processing
    """
    
    # If no specific file path provided, find the most recent CSV file
    if csv_file_path is None:
        # Look for CSV files in the current directory
        csv_files = [f for f in os.listdir('.') if f.startswith('premier_league_squad_values') and f.endswith('.csv')]
        
        if not csv_files:
            print("No CSV files found. Please run the extraction script first or provide a file path.")
            return None, None
        
        # Sort by modification time to get the most recent
        csv_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
        csv_file_path = csv_files[0]
        print(f"Using most recent file: {csv_file_path}")
    
    try:
        # Load the CSV file
        print(f"Loading CSV file: {csv_file_path}")
        df = pd.read_csv(csv_file_path, encoding='utf-8')
        
        # Display the columns to help identify correct column names
        print("\nColumns found in CSV:")
        for i, col in enumerate(df.columns):
            print(f"{i}: {col}")
        
        # Try to identify the team and value columns automatically
        team_column = None
        value_column = None
        
        # Common column name patterns for team names
        team_patterns = ['team', 'club', 'squad', 'name', 'verein']
        # Common column name patterns for squad values
        value_patterns = ['value', 'worth', 'markt', 'gesamt', 'total', 'squad']
        
        for col in df.columns:
            col_lower = col.lower()
            # Check for team column
            if any(pattern in col_lower for pattern in team_patterns) and team_column is None:
                team_column = col
            # Check for value column
            if any(pattern in col_lower for pattern in value_patterns) and value_column is None:
                value_column = col
        
        # If automatic detection failed, ask for column indices
        if team_column is None or value_column is None:
            print("\nCould not automatically identify columns. Please specify:")
            team_idx = int(input("Enter the column index for team names (first column is 0): "))
            value_idx = int(input("Enter the column index for squad values: "))
            team_column = df.columns[team_idx]
            value_column = df.columns[value_idx]
        
        print(f"\nUsing column '{team_column}' for team names")
        print(f"Using column '{value_column}' for squad values")
        
        # Create the dictionary
        team_dict = {}
        
        for _, row in df.iterrows():
            team_name = row[team_column]
            squad_value = row[value_column]
            
            # Clean the data
            if pd.notna(team_name) and pd.notna(squad_value):
                # Convert team name to string and strip whitespace
                team_name = str(team_name).strip()
                
                # Clean the value - remove currency symbols, commas, etc.
                if isinstance(squad_value, str):
                    # Remove currency symbols, commas, spaces
                    value_clean = str(squad_value).strip()
                    # Remove common currency symbols and abbreviations
                    for symbol in ['€', '£', '$', 'm', 'bn', 'million', 'billion', ',', ' ']:
                        value_clean = value_clean.replace(symbol, '')
                else:
                    value_clean = squad_value
                
                team_dict[team_name] = value_clean
        
        print(f"\nSuccessfully created dictionary with {len(team_dict)} teams")
        
        # Display the dictionary
        print("\n=== TEAM SQUAD VALUES DICTIONARY ===")
        print("=" * 50)
        for team, value in team_dict.items():
            print(f"{team}: {value}")
        
        # Save the dictionary to a JSON file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_filename = f'team_squad_dict_{timestamp}.json'
        
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(team_dict, f, indent=2, ensure_ascii=False)
        
        print(f"\nDictionary saved to: {json_filename}")
        
        return team_dict, df
        
    except FileNotFoundError:
        print(f"Error: File '{csv_file_path}' not found.")
        return None, None
    except Exception as e:
        print(f"An error occurred: {e}")
        return None, None

# Alternative function with more robust value parsing
def load_csv_and_create_team_dict_advanced(csv_file_path=None):
    """
    Advanced version that better handles different value formats.
    """
    
    if csv_file_path is None:
        csv_files = [f for f in os.listdir('.') if f.startswith('premier_league_squad_values') and f.endswith('.csv')]
        if not csv_files:
            print("No CSV files found.")
            return None, None
        csv_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
        csv_file_path = csv_files[0]
    
    try:
        # Load CSV with different encodings if needed
        try:
            df = pd.read_csv(csv_file_path, encoding='utf-8')
        except UnicodeDecodeError:
            df = pd.read_csv(csv_file_path, encoding='latin-1')
        
        print(f"Loaded CSV with {len(df)} rows and {len(df.columns)} columns")
        print("\nFirst few rows:")
        print(df.head())
        
        # Let user select columns
        print("\nAvailable columns:")
        for i, col in enumerate(df.columns):
            print(f"{i}: {col}")
        
        # Try to guess which columns to use
        team_col_idx = None
        value_col_idx = None
        
        for i, col in enumerate(df.columns):
            col_lower = col.lower()
            # Look for team name columns
            if any(word in col_lower for word in ['team', 'club', 'name', 'squad', 'verein']):
                if team_col_idx is None:
                    team_col_idx = i
            
            # Look for value columns
            if any(word in col_lower for word in ['value', 'worth', 'markt', 'total', 'gesamt', 'market']):
                if value_col_idx is None:
                    value_col_idx = i
        
        # If we couldn't guess, ask user
        if team_col_idx is None:
            team_col_idx = int(input("Enter column index for team names: "))
        if value_col_idx is None:
            value_col_idx = int(input("Enter column index for squad values: "))
        
        team_col = df.columns[team_col_idx]
        value_col = df.columns[value_col_idx]
        
        print(f"\nUsing '{team_col}' for team names and '{value_col}' for values")
        
        # Create dictionary with cleaned values
        team_dict = {}
        
        def parse_squad_value(value):
            """Parse squad value from various formats"""
            if pd.isna(value):
                return None
            
            value_str = str(value).strip()
            
            # Try to extract numeric value
            import re
            
            # Remove all non-numeric characters except decimal points
            # First, handle million/billion abbreviations
            if 'bn' in value_str.lower() or 'billion' in value_str.lower():
                # Convert billions to millions (assuming 1 billion = 1000 million)
                num_match = re.search(r'[\d,.]+', value_str)
                if num_match:
                    num = float(num_match.group().replace(',', ''))
                    return num * 1000  # Convert billion to million
            
            elif 'm' in value_str.lower() or 'million' in value_str.lower():
                # Already in millions
                num_match = re.search(r'[\d,.]+', value_str)
                if num_match:
                    return float(num_match.group().replace(',', ''))
            
            else:
                # Try to extract any number
                num_match = re.search(r'[\d,.]+', value_str)
                if num_match:
                    return float(num_match.group().replace(',', ''))
            
            return value_str  # Return original if we can't parse
        
        for idx, row in df.iterrows():
            team_name = str(row[team_col]).strip()
            squad_value = parse_squad_value(row[value_col])
            
            if team_name and squad_value is not None:
                team_dict[team_name] = squad_value
        
        print(f"\nCreated dictionary with {len(team_dict)} teams")
        
        # Display sorted by value (highest first)
        print("\n=== TEAMS BY SQUAD VALUE (Highest to Lowest) ===")
        sorted_teams = sorted(team_dict.items(), key=lambda x: float(x[1]) if isinstance(x[1], (int, float)) else 0, reverse=True)
        
        for team, value in sorted_teams:
            if isinstance(value, (int, float)):
                print(f"{team}: €{value:,.1f}m")
            else:
                print(f"{team}: {value}")
        return team_dict, df
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return None, None

# Simple function if you know the exact column names
def simple_load_and_dict(csv_file_path, team_col='Team', value_col='Squad Value'):
    """
    Simple function to load CSV and create dictionary when you know column names.
    
    Parameters:
    csv_file_path (str): Path to CSV file
    team_col (str): Name of team column
    value_col (str): Name of value column
    
    Returns:
    dict: Team name -> Squad value mapping
    """
    try:
        df = pd.read_csv(csv_file_path)
        
        # Check if columns exist
        if team_col not in df.columns:
            print(f"Column '{team_col}' not found. Available columns: {list(df.columns)}")
            return None
        
        if value_col not in df.columns:
            print(f"Column '{value_col}' not found. Available columns: {list(df.columns)}")
            return None
        
        # Create dictionary
        team_dict = dict(zip(df[team_col], df[value_col]))
        
        print(f"Successfully created dictionary with {len(team_dict)} teams")
        print("\nDictionary contents:")
        for team, value in team_dict.items():
            print(f"  {team}: {value}")
        
        return team_dict
        
    except Exception as e:
        print(f"Error: {e}")
        return None


print("=== Premier League Squad Value Dictionary Creator ===")
print("This script loads a CSV file and creates a team->value dictionary")
print("-" * 60)
    
# Use the most recent file
team_dict, df = load_csv_and_create_team_dict_advanced()
    
if team_dict:
    print("\n✓ Successfully created team dictionary!")
    print(f"✓ Total teams: {len(team_dict)}")
        
    # Example of how to use the dictionary
    print("\n=== EXAMPLE USAGE ===")
    print("You can now access squad values by team name:")
        
    # Get a sample team
    if team_dict:
        sample_team = list(team_dict.keys())[0]
        print(f"\nteam_dict['{sample_team}'] = {team_dict[sample_team]}")
            
        # Find team with highest value
        try:
            # Convert values to float for comparison
            numeric_dict = {k: (float(v) if isinstance(v, (int, float, str)) and 
                                str(v).replace('.', '').replace(',', '').isdigit() else 0) 
                            for k, v in team_dict.items()}
            highest_team = max(numeric_dict, key=numeric_dict.get)
            print(f"\nTeam with highest squad value: {highest_team} ({team_dict[highest_team]})")
        except:
            pass


# begin simulation of prem based on probabilities
###############################################################################
# Modifying the scaling on alpha chaneges the variance in the prem by a lot!!!
# alpha calculation
def alpha(x, tot):
    return 15*(x/tot)


# Player A's payoff functions
def g_a_aa(x):
    return (3*np.e**(x) + 1) / (np.e**(x) + 1 + np.e**(-x))


def g_a_da(x):
    return (3*np.e**(x) + 2) / (np.e**(x) + 2 + 2*np.e**(-x))


def g_a_ad(x):
    return (6*np.e**(x) + 2) / (2*np.e**(x) + 2 + np.e**(-x))


def g_a_dd(x):
    return (3*np.e**(x) + 3) / (np.e**(x) + 3 + np.e**(-x))


# Player B payoff functions
def g_b_aa(x):
    return (3*np.e**(x) + 1) / (np.e**(x) + 1 + np.e**(-x))


def g_b_da(x):
    return (3*np.e**(-x) + 2) / (np.e**(x) + 2 + 2*np.e**(-x))


def g_b_ad(x):
    return (6*np.e**(-x) + 2) / (2*np.e**(x) + 2 + np.e**(-x))


def g_b_dd(x):
    return (3*np.e**(x) + 3) / (np.e**(x) + 3 + np.e**(-x))


# Probability functions
def q(x):
    return (g_a_ad(x)-g_a_dd(x))/(g_a_da(x)-g_a_dd(x) + g_a_ad(x)-g_a_aa(x))


def p(x):
    return (g_b_da(x)-g_b_dd(x))/(g_b_ad(x)-g_b_dd(x) + g_b_da(x)-g_b_aa(x))


def p_aa(x):
    return np.array([(np.e**(x)) / (np.e**(x) + 1 + np.e**(-x)), (1) / (np.e**(x) + 1 + np.e**(-x)), (np.e**(-x)) / (np.e**(x) + 1 + np.e**(-x))])


def p_da(x):
    return np.array([(np.e**(x)) / (np.e**(x) + 2 + 2*np.e**(-x)),(2) / (np.e**(x) + 2 + 2*np.e**(-x)), (2*np.e**(-x)) / (np.e**(x) + 2 + 2*np.e**(-x))])

def p_ad(x):
    return np.array([(2*np.e**(x)) / (2*np.e**(x) + 2 + np.e**(-x)),(2) / (2*np.e**(x) + 2 + np.e**(-x)), (np.e**(-x)) / (2*np.e**(x) + 2 + np.e**(-x))])

def p_dd(x):
    return np.array([(np.e**(x)) / (np.e**(x) + 3 + np.e**(-x)),(3) / (np.e**(x) + 3 + np.e**(-x)), (np.e**(-x)) / (np.e**(x) + 3 + np.e**(-x))])

def simulate_game(gamma):
    if gamma > -1.55:
        return p_aa(gamma)
    else:
        q_val = q(gamma)
        p_val = p(gamma)
        player1 = 1 if random.random() < p_val else 0
    
        player2 = 1 if random.random() < q_val else 0
        if player1 == 1 and player2 == 1:
            return p_aa(gamma)
        elif player1 == 1 and player2 == 0:
            return p_ad(gamma)
        elif player1 == 0 and player2 == 1:
            return p_da(gamma)
        else:
            return p_dd(gamma)

    
def simulate_team_season(team, teams_dict):
    """
    Simulate a season for a team where each opponent is played twice.
    Uses match probability vectors to generate actual match outcomes.
    Returns total points for the season.
    """
    total_points = 0
    team_value = teams_dict.get(team, None)
    
    if team_value is None:
        print(f"Team '{team}' not found in dictionary.")
        return None
    
    # Compute total value and alpha for this team
    total_value = sum([v for v in teams_dict.values() if isinstance(v, (int, float))])
    team_alpha = alpha(team_value, total_value)
    
    for opponent, opp_value in teams_dict.items():
        if opponent == team:
            continue  # No self-match
        
        gamma = team_alpha - alpha(opp_value, total_value)
        
        # ---- Play opponent TWICE ----
        for _ in range(2):
            # probability vector: [p_win, p_draw, p_loss]
            probs = simulate_game(gamma)

            # Realize actual outcome
            outcome = np.random.choice(["W", "D", "L"], p=probs)

            # Award points
            if outcome == "W":
                total_points += 3
            elif outcome == "D":
                total_points += 1
            # else L → 0 points (nothing added)

    return total_points
# Simulate full league season
def simulate_league_season(teams_dict):
    league_results = {}
    
    for team in teams_dict.keys():
        points = simulate_team_season(team, teams_dict)
        if points is not None:
            league_results[team] = points
    
    # Sort results by points
    sorted_results = dict(sorted(league_results.items(), key=lambda item: item[1], reverse=True))
    
    # Standard printed results
    print("\n=== LEAGUE SEASON RESULTS ===")
    print("=" * 40)
    for rank, (team, points) in enumerate(sorted_results.items(), start=1):
        print(f"{rank}. {team}: {points:.2f} points")
    
    # -------- LATEX TABLE OUTPUT --------
    print("\n\n=== LATEX TABLE (copy into Overleaf) ===")
    print(r"\begin{table}[h!]")
    print(r"\centering")
    print(r"\begin{tabular}{|c|l|c|}")
    print(r"\hline")
    print(r"Rank & Team & Points \\ \hline")
    
    for rank, (team, points) in enumerate(sorted_results.items(), start=1):
        print(f"{rank} & {team} & {points:.2f} \\\\ \\hline")
    
    print(r"\end{tabular}")
    print(r"\caption{League Season Results}")
    print(r"\end{table}")
    
    return sorted_results


print("=== Premier League Squad Value Dictionary Creator ===")
print("This script loads a CSV file and creates a team->value dictionary")
print("-" * 60)
    
# Ask user if they want to specify a file or use the most recent
team_dict, df = load_csv_and_create_team_dict_advanced()
    
if team_dict:
    print("\n✓ Successfully created team dictionary!")
    print(f"✓ Total teams: {len(team_dict)}")

    # Example of how to use the dictionary
    print("\n=== EXAMPLE USAGE ===")
    print("You can now access squad values by team name:")

    # Get a sample team
    if team_dict:
        sample_team = list(team_dict.keys())[0]
        print(f"\nteam_dict['{sample_team}'] = {team_dict[sample_team]}")
            
        # Find team with highest value
        try:
            # Convert values to float for comparison
            numeric_dict = {k: (float(v) if isinstance(v, (int, float, str)) and 
                                str(v).replace('.', '').replace(',', '').isdigit() else 0) 
                            for k, v in team_dict.items()}
            highest_team = max(numeric_dict, key=numeric_dict.get)
            print(f"\nTeam with highest squad value: {highest_team} ({team_dict[highest_team]})")
        except:
            pass
# Simulate a league season
print("\n=== SIMULATING LEAGUE SEASON ===")
simulate_league_season(team_dict)