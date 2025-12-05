import requests
from bs4 import BeautifulSoup
import pandas as pd
import csv
import json
from datetime import datetime

def extract_transfermarkt_table(url):
    """
    Extract the squad value table from Transfermarkt and save it in multiple formats
    """
    
    # Set headers to mimic a real browser
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Referer': 'https://www.transfermarkt.co.uk/',
        'DNT': '1',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'same-origin',
        'Cache-Control': 'max-age=0',
    }
    
    try:
        print(f"Fetching data from: {url}")
        response = requests.get(url, headers=headers)
        response.raise_for_status()  # Raise exception for HTTP errors
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find the table - Transfermarkt typically uses class 'items' for their tables
        table = soup.find('table', class_='items')
        
        if not table:
            # Try alternative approach
            table = soup.find('div', {'id': 'yw1'}).find('table') if soup.find('div', {'id': 'yw1'}) else None
            
        if not table:
            print("Could not find the table on the page.")
            return None
        
        # Extract headers
        headers = []
        thead = table.find('thead')
        if thead:
            header_row = thead.find('tr')
            headers = [th.get_text(strip=True) for th in header_row.find_all('th')]
        
        # Extract rows
        rows = []
        tbody = table.find('tbody')
        
        for row in tbody.find_all('tr'):
            # Extract data from each cell
            cells = row.find_all('td')
            
            # Process each cell to extract text and handle nested elements
            row_data = []
            for cell in cells:
                # Get clean text, removing extra whitespace
                cell_text = cell.get_text(strip=True)
                row_data.append(cell_text)
            
            if row_data:  # Only add if we have data
                rows.append(row_data)
        
        # If no headers were found in thead, try to infer from first row
        if not headers and rows:
            headers = [f"Column_{i}" for i in range(len(rows[0]))]
        
        print(f"Successfully extracted {len(rows)} rows with {len(headers)} columns")
        
        # Create a DataFrame for easier manipulation
        df = pd.DataFrame(rows, columns=headers)
        
        # Save to different formats
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save as CSV
        csv_filename = f'premier_league_squad_values_{timestamp}.csv'
        df.to_csv(csv_filename, index=False, encoding='utf-8')
        print(f"Data saved as CSV: {csv_filename}")
        
        # Save as JSON
        json_filename = f'premier_league_squad_values_{timestamp}.json'
        df.to_json(json_filename, orient='records', indent=2)
        print(f"Data saved as JSON: {json_filename}")
        
        # Create and save dictionary
        dict_data = df.to_dict('records')
        dict_filename = f'premier_league_squad_values_{timestamp}.txt'
        with open(dict_filename, 'w', encoding='utf-8') as f:
            f.write("Premier League Squad Values Dictionary:\n")
            f.write("=" * 50 + "\n\n")
            for i, item in enumerate(dict_data, 1):
                f.write(f"Team {i}:\n")
                for key, value in item.items():
                    f.write(f"  {key}: {value}\n")
                f.write("\n")
        print(f"Data saved as dictionary text file: {dict_filename}")
        
        # Display preview
        print("\n=== PREVIEW OF EXTRACTED DATA ===")
        print(df.head().to_string())
        
        return df, dict_data
        
    except requests.exceptions.RequestException as e:
        print(f"Error fetching the webpage: {e}")
        return None
    except Exception as e:
        print(f"An error occurred: {e}")
        return None

# Alternative function using pandas read_html (simpler but may not work if site blocks it)
def extract_with_pandas(url):
    """Alternative method using pandas read_html"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        tables = pd.read_html(url, header=0, attrs={'class': 'items'})
        
        if tables:
            df = tables[0]
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            df.to_csv(f'premier_league_squad_values_pandas_{timestamp}.csv', index=False)
            print(f"Successfully extracted table with pandas. Saved to CSV.")
            return df
    except Exception as e:
        print(f"Pandas extraction failed: {e}")
        return None

# Main execution
if __name__ == "__main__":
    url = "https://www.transfermarkt.co.uk/premier-league/marktwerteverein/wettbewerb/GB1/stichtag/2025-11-15/plus/1"
    
    print("Attempting to extract Premier League squad value data...")
    print("-" * 60)
    
    # Try the BeautifulSoup method first
    result = extract_transfermarkt_table(url)
    
    # If that fails, try pandas method
    if not result:
        print("\nTrying alternative method with pandas...")
        extract_with_pandas(url)
    
    print("\nExtraction process completed!")