import requests
from bs4 import BeautifulSoup
import pandas as pd
from typing import List, Dict
import logging

# Configure logging for better error tracking
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def scrape_books(url: str, timeout: int = 10) -> List[Dict]:
    """
    Scrape book data from the specified URL.
    
    Args:
        url (str): The URL to scrape
        timeout (int): Request timeout in seconds
        
    Returns:
        List[Dict]: List of dictionaries containing book information
    """
    books_data = []
    
    try:
        # Step 1: Fetch the webpage with error handling
        logger.info(f"Fetching data from {url}")
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()  # Raise an exception for bad status codes
        logger.info(f"Successfully fetched page. Status code: {response.status_code}")
        
    except requests.exceptions.Timeout:
        logger.error(f"Timeout error: The request took longer than {timeout} seconds")
        return books_data
    except requests.exceptions.ConnectionError:
        logger.error("Connection error: Failed to connect to the website")
        return books_data
    except requests.exceptions.HTTPError as e:
        logger.error(f"HTTP error occurred: {e.response.status_code}")
        return books_data
    except Exception as e:
        logger.error(f"An unexpected error occurred: {str(e)}")
        return books_data
    
    try:
        # Step 2: Parse the HTML content
        soup = BeautifulSoup(response.content, 'html.parser')
        logger.info("HTML content parsed successfully")
        
        # Step 3: Find all book containers
        # Each book is in an <article> tag with class "product_pod"
        books = soup.find_all('article', class_='product_pod')
        logger.info(f"Found {len(books)} books on the page")
        
        # Step 4: Extract information from each book
        for book in books:
            try:
                # Extract book title from the h3 > a tag
                title_element = book.h3.a
                title = title_element.get('title') if title_element else 'N/A'
                
                # Extract price: format is "£XX.XX", remove £ and convert to float
                price_element = book.find('p', class_='price_color')
                price_text = price_element.text.strip() if price_element else '0.00'
                # Remove currency symbol and convert to float
                price = float(price_text.replace('£', ''))
                
                # Extract stock availability: check if "In stock" is in the class or text
                stock_element = book.find('p', class_='instock availability')
                stock_status = stock_element.text.strip() if stock_element else 'Unknown'
                # Simplify to "In stock" or "Out of stock"
                availability = 'In stock' if 'In stock' in stock_status else 'Out of stock'
                
                # Extract star rating: it's in a <p> with class "star-rating" and another class for the rating
                rating_element = book.find('p', class_='star-rating')
                rating_class = rating_element.get('class', []) if rating_element else []
                # The rating is stored as a class like "Three", "Four", etc.
                rating = next((cls for cls in rating_class if cls in ['One', 'Two', 'Three', 'Four', 'Five']), 'Unknown')
                
                # Create a dictionary for this book and add to list
                book_info = {
                    'Title': title,
                    'Price': price,
                    'Availability': availability,
                    'Star Rating': rating
                }
                books_data.append(book_info)
                logger.debug(f"Extracted: {title} - £{price}")
                
            except AttributeError as e:
                logger.warning(f"Error parsing a book element: {str(e)}")
                continue
            except ValueError as e:
                logger.warning(f"Error converting price to float: {str(e)}")
                continue
            except Exception as e:
                logger.warning(f"Unexpected error parsing book: {str(e)}")
                continue
        
        logger.info(f"Successfully extracted data from {len(books_data)} books")
        
    except Exception as e:
        logger.error(f"Error parsing HTML content: {str(e)}")
        return books_data
    
    return books_data


def create_dataframe(books_data: List[Dict]) -> pd.DataFrame:
    """
    Create a Pandas DataFrame from the scraped data.
    
    Args:
        books_data (List[Dict]): List of book dictionaries
        
    Returns:
        pd.DataFrame: DataFrame containing the book data
    """
    try:
        df = pd.DataFrame(books_data)
        logger.info(f"Created DataFrame with shape: {df.shape}")
        return df
    except Exception as e:
        logger.error(f"Error creating DataFrame: {str(e)}")
        return pd.DataFrame()


def export_to_csv(df: pd.DataFrame, filename: str = 'books_portfolio.csv') -> bool:
    """
    Export the DataFrame to a CSV file.
    
    Args:
        df (pd.DataFrame): The DataFrame to export
        filename (str): Name of the output CSV file
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        df.to_csv(filename, index=False, encoding='utf-8')
        logger.info(f"CSV file '{filename}' created successfully")
        logger.info(f"File contains {len(df)} records")
        return True
    except PermissionError:
        logger.error(f"Permission denied: Cannot write to '{filename}'")
        return False
    except Exception as e:
        logger.error(f"Error exporting to CSV: {str(e)}")
        return False


def main():
    """Main function to orchestrate the scraping process."""
    
    # Configuration
    URL = 'http://books.toscrape.com/'
    OUTPUT_FILE = 'books_portfolio.csv'
    
    logger.info("=" * 60)
    logger.info("Starting Books.Toscrape.com Web Scraping Project")
    logger.info("=" * 60)
    
    # Step 1: Scrape the website
    books_data = scrape_books(URL)
    
    if not books_data:
        logger.error("No data was scraped. Exiting.")
        return
    
    # Step 2: Create DataFrame
    df = create_dataframe(books_data)
    
    if df.empty:
        logger.error("DataFrame is empty. Exiting.")
        return
    
    # Step 3: Display the data
    logger.info("\nFirst few records:")
    print("\n" + df.head(10).to_string())
    
    # Step 4: Display summary statistics
    logger.info("\nDataFrame Summary:")
    print(f"\nTotal books scraped: {len(df)}")
    print(f"Average price: £{df['Price'].mean():.2f}")
    print(f"In stock: {(df['Availability'] == 'In stock').sum()}")
    print(f"Out of stock: {(df['Availability'] == 'Out of stock').sum()}")
    print(f"\nRating distribution:")
    print(df['Star Rating'].value_counts().sort_index())
    
    # Step 5: Export to CSV
    success = export_to_csv(df, OUTPUT_FILE)
    
    if success:
        logger.info("=" * 60)
        logger.info("Scraping completed successfully!")
        logger.info(f"Data saved to: {OUTPUT_FILE}")
        logger.info("=" * 60)
    else:
        logger.error("Failed to export data to CSV")


if __name__ == '__main__':
    main()
