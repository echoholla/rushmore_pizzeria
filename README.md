# 🍕 Rushmore Pizzeria — Data Engineering Project

## 🔍 Project Overview
The **Rushmore Pizzeria** project simulates a real-world data system for a chain of pizza restaurants. It demonstrates the complete workflow of a data engineer — from **database design** and **data generation** to **logging**, **error handling**, and **business analytics** using SQL.

The goal of this project is to create a fully functional **cloud database** system designed to replicate a real pizza restaurant's operations from ingredients to menu item, customers, and thousands of orders. it is populated with synthetic business data to analyze key business metrics such as total revenue, customer spending, and order trends.


## 🧠 Project Architecture

**Architecture Summary**
1. **Cloud PostgreSQL Database (on Azure):**  
A managed PostgreSQL instance hosted on Azure serves as the central data store. It contains all business data (stores, customers, orders, menu items, ingredients, etc.) This is where all generated data is stored, queried and analysed. 

2. **Python Scripts (Data Generation and Processing):**  
 `populate.py` — This acts as the engine of the system:

1. Connects securely to the Azure PostgreSQL database
2. Generates realistic artificial data using Faker
3. Applies all business logic (recipes, quantities, pricing, totals)
4. Populates all tables in the correct dependency order
5. Supports data regeneration via clean TRUNCATE ... CASCADE
6. Provides detailed console + file logs via the logger

`logger.py` - This handles centralized logging:

1. Writes logs to the console and also to the /logs folder
2. Captures errors, warnings, insert counts, and timestamps
3. Helps with debugging and tracking the flow of the populate script
Together, these scripts form the application layer that powers the entire data pipeline.

`Faker` - The Faker library is the backbone of data generation. For this project, it produces realistic customer names, addresses, timestamps, menu descriptions, random selections for orders, store details. PostgreSQL cloud database stores this synthetic dataset, while the Python script orchestrates generation and insertion.

3. **Secure Configuration using .env File:**  
This Securely stores database credentials using `dotenv`. A .env file is ideal for environmental variables.
To ensure security and best practices, PostgreSQL database credentials was stored in a **.env file** and used the python-dotenv library to load them at runtime. This approach prevents exposing sensitive credentials in the code and allows easy reconfiguration if the database connection changes. This allows the script to read connection details without hardcoding sensitive data. A .gitignore file ensures .env is never pushed to GitHub.

**pgAdmin:**  
This was used for verifying data and performing analytics visualization. This is where we create our Schema

**Data Modelling**
7 tables was modelled and created for stores, customers, menu-items, ingredients, item-ingredients, order and order-items and we normalize using 3NF. This helped avoid duplicate data, update anomalies and mixed responsibilities in one table 

3NF =“Each table represents one thing, and every non-key column depends only on the primary key.”
[This is a ERD of the database schema](ERD.drawio.pdf)

## How to Run the Python Script
Before running the python script, required dependencies were installed. 

The populate.py script automates the generation of high-quality, realistic synthetic data for the RushMore Pizzeria cloud database. Using the Faker library, it creates thousands of fake customers, orders, menu items, and more—without using any real personal data.

The script connects securely to an Azure-hosted PostgreSQL instance via psycopg2, with all credentials stored safely inside a .env file. Each table is populated in the correct relational order to maintain data integrity: stores → ingredients → menu items → recipes → customers → orders → order items.

Every order is also linked to a realistic set of order items, simulating what happens in a real pizzeria. This creates a dataset that behaves like a true business: thousands of customers, tens of thousands of order line items, and realistic financial totals.

By generating 10,000+ rows of clean, relational data, the script allows the system to be stress-tested, evaluated for performance, and future analytics. In summary, the script proves that the database is scalable, consistent, and analytics-ready.

How to run this project,
1. The project folder structure is like below

rushmore-pizza/
│
├── populate.py
├── schema.sql
├── logger.py
├── requirements.txt
└── .env

2. Create the .env file and add:

DB_HOST=<your-host>
DB_PORT=5432
DB_NAME=<your-database-name>
DB_USER=<your-username>
DB_PASSWORD=<your-password>

3. Install dependencies and make sure virtual environment is activated

4. Create Your Database Tables

Open pgAdmin → your database → run schema.sql. This creates: Stores, Ingredients, Menu_Items, Item_Ingredients, Customers, Orders, Order_Items.
All with proper constraints and relationships.

5. Run the data populate script(python populate.py) 

## ⚙️ Step-by-Step Process: How the System Works

**1️⃣ Connect** -  Logs in to your cloud PostgreSQL using credentials from `.env`. This establishes a secure database connection for all transactions. 
**2️⃣ Create Stores** - Generates fake store locations (address, city, phone). This Represents multiple pizza branches across regions. 
**3️⃣ Create Ingredients** - Adds fake stock items and measurements (e.g. “Mozzarella Cheese”, “Tomato Sauce”) and  simulates inventory data used in recipes.
**4️⃣ Create Menu Items** - Creates fake pizzas, drinks, sides, and desserts with random prices. This defines what’s sold to customers. 
**5️⃣ Link Recipes (Item_Ingredients)** - Connects each menu item to the ingredients it uses. This establishes the recipe relationships between items and stock. 
**6️⃣ Create Customers** - Generates thousands of fake people using the Faker library and populates the customer table for future order simulation.
**7️⃣ Create Orders & Order Items** - Simulates 8,000+ fake orders with 3–5 items per order (~25,000+ order lines) and Tests the system’s capacity and builds realistic sales data. |
**8️⃣ Commit Changes** - Saves all the inserted data and closes the connection. It also finalizes transactions and the database is now ready for analytics. 
**Centralized Logger (`logger.py`)** - Tracks each step in real-time and records messages in both console and file logs. This enables transparency, debugging, and professional monitoring of the pipeline.


## Challenges & How We Overcame Them

**Logging Conflicts**
Initially, `logging` created duplicate log entries and  didn’t write to file properly. A **centralized logger module** (`logger.py`) with both `StreamHandler` (console) and `FileHandler` was implemented and `get_logger(__name__)` was used for consistent usage across scripts. 

**Data Truncation Errors** 
PostgreSQL raised `value too long for type character varying(20)` during inserts. **ALTER TABLE** was used to increase column sizes to `VARCHAR(50)`.

**Duplicate Email Errors**
When rerunning population, `unique` Faker data clashed with previous inserts. `TRUNCATE ... RESTART IDENTITY CASCADE` command was added at the start of each run to **clear old data** before repopulating.

## Results & Business Insights
some queries were run on the pg admin to generate some business insights 
1. What is the total sales revenue per store?
2. Who are the top 10 most valuable customers (by total spending)? 
3. What is the most popular menu item (by quantity sold) across all stores? 
4. What is the average order value? 
To answer these questions some queries were used to generate insight into this question this can ne seen in the screenshots below.
![alt text](image-2.png)
![alt text](image-3.png)
![alt text](image-4.png)
![alt text](image-5.png).