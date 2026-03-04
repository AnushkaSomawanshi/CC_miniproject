"""
database.py
This module handles all MySQL database operations for the image processing platform.
It manages connections to AWS RDS MySQL database and performs CRUD operations.
"""

import pymysql
import os
from datetime import datetime

# Database configuration
# NOTE: Replace these with your actual AWS RDS credentials
DB_CONFIG = {
    'host': os.environ.get('DB_HOST', 'your-rds-endpoint.rds.amazonaws.com'),
    'user': os.environ.get('DB_USER', 'admin'),
    'password': os.environ.get('DB_PASSWORD', 'your-password'),
    'database': os.environ.get('DB_NAME', 'image_storage'),
    'port': int(os.environ.get('DB_PORT', 3306))
}


def get_database_connection():
    """
    Establishes and returns a connection to the MySQL database.
    
    Returns:
        connection: MySQL database connection object
        
    Raises:
        Exception: If connection fails
    """
    try:
        connection = pymysql.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            database=DB_CONFIG['database'],
            port=DB_CONFIG['port'],
            cursorclass=pymysql.cursors.DictCursor
        )
        print("✓ Database connection established successfully")
        return connection
    except Exception as e:
        print(f"✗ Database connection failed: {str(e)}")
        raise


def create_images_table():
    """
    Creates the 'images' table in the database if it doesn't exist.
    
    Table structure:
        - id: Primary key (auto-increment)
        - file_name: Name of the uploaded image
        - original_size: Size of original image in bytes
        - processed_size: Size of processed image in bytes
        - upload_time: Timestamp of upload
        - image_url: S3 URL of the processed image
    """
    connection = None
    try:
        connection = get_database_connection()
        cursor = connection.cursor()
        
        # SQL query to create images table
        create_table_query = """
        CREATE TABLE IF NOT EXISTS images (
            id INT AUTO_INCREMENT PRIMARY KEY,
            file_name VARCHAR(255) NOT NULL,
            original_size INT NOT NULL,
            processed_size INT NOT NULL,
            upload_time DATETIME NOT NULL,
            image_url VARCHAR(500) NOT NULL,
            INDEX idx_upload_time (upload_time),
            INDEX idx_file_name (file_name)
        )
        """
        
        cursor.execute(create_table_query)
        connection.commit()
        print("✓ Images table created successfully (or already exists)")
        
    except Exception as e:
        print(f"✗ Error creating table: {str(e)}")
        raise
    finally:
        if connection:
            connection.close()


def insert_image_metadata(file_name, original_size, processed_size, image_url):
    """
    Inserts image metadata into the database.
    
    Args:
        file_name (str): Name of the image file
        original_size (int): Size of original image in bytes
        processed_size (int): Size of processed image in bytes
        image_url (str): S3 URL of the processed image
        
    Returns:
        int: ID of the inserted record
        
    Raises:
        Exception: If insertion fails
    """
    connection = None
    try:
        connection = get_database_connection()
        cursor = connection.cursor()
        
        # Current timestamp
        upload_time = datetime.now()
        
        # SQL query to insert image metadata
        insert_query = """
        INSERT INTO images (file_name, original_size, processed_size, upload_time, image_url)
        VALUES (%s, %s, %s, %s, %s)
        """
        
        cursor.execute(insert_query, (file_name, original_size, processed_size, upload_time, image_url))
        connection.commit()
        
        # Get the ID of the inserted record
        image_id = cursor.lastrowid
        print(f"✓ Image metadata inserted successfully (ID: {image_id})")
        
        return image_id
        
    except Exception as e:
        print(f"✗ Error inserting image metadata: {str(e)}")
        if connection:
            connection.rollback()
        raise
    finally:
        if connection:
            connection.close()


def get_image_metadata(image_id):
    """
    Retrieves image metadata from the database by ID.
    
    Args:
        image_id (int): ID of the image record
        
    Returns:
        dict: Image metadata or None if not found
    """
    connection = None
    try:
        connection = get_database_connection()
        cursor = connection.cursor()
        
        # SQL query to retrieve image metadata
        select_query = "SELECT * FROM images WHERE id = %s"
        cursor.execute(select_query, (image_id,))
        
        result = cursor.fetchone()
        return result
        
    except Exception as e:
        print(f"✗ Error retrieving image metadata: {str(e)}")
        return None
    finally:
        if connection:
            connection.close()


def get_all_images():
    """
    Retrieves all image records from the database.
    
    Returns:
        list: List of all image metadata dictionaries
    """
    connection = None
    try:
        connection = get_database_connection()
        cursor = connection.cursor()
        
        # SQL query to retrieve all images
        select_query = "SELECT * FROM images ORDER BY upload_time DESC"
        cursor.execute(select_query)
        
        results = cursor.fetchall()
        return results
        
    except Exception as e:
        print(f"✗ Error retrieving images: {str(e)}")
        return []
    finally:
        if connection:
            connection.close()


# Initialize the database table when this module is imported
if __name__ == "__main__":
    # This will create the table if run directly
    print("Initializing database...")
    create_images_table()
    print("Database initialization complete!")
