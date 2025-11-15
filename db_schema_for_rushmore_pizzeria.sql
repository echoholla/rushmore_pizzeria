-- RushMore Pizzeria Database
-- Schema for Capstone Project
-- ==========================

-- Drop tables in reverse dependency order (for dev/testing)
DROP TABLE IF EXISTS Order_Items CASCADE;
DROP TABLE IF EXISTS Orders CASCADE;
DROP TABLE IF EXISTS Item_Ingredients CASCADE;
DROP TABLE IF EXISTS Menu_Items CASCADE;
DROP TABLE IF EXISTS Ingredients CASCADE;
DROP TABLE IF EXISTS Customers CASCADE;
DROP TABLE IF EXISTS Stores CASCADE;


-- ===========
-- STORES
-- ===========
CREATE TABLE Stores(
	store_id SERIAL PRIMARY KEY,
	address VARCHAR(255) NOT NULL,
	city VARCHAR(100) NOT NULL,
	phone_number VARCHAR(20) UNIQUE NOT NULL,
	opened_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===========
-- CUSTOMERS
-- ===========
CREATE TABLE customers(
	customer_id SERIAL PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name  VARCHAR(100) NOT NULL,
	email      VARCHAR(255) UNIQUE NOT NULL,
    phone_number VARCHAR(20) UNIQUE NOT NULL,
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===========
-- INGREDIENTS
-- ===========
CREATE TABLE Ingredients (
    ingredient_id   SERIAL PRIMARY KEY,
    name            VARCHAR(100) UNIQUE NOT NULL,
    stock_quantity  NUMERIC(10, 2) NOT NULL DEFAULT 0,
    unit            VARCHAR(20) NOT NULL
);

-- ===========
-- MENU ITEMS
-- ===========
CREATE TABLE Menu_Items (
    item_id   SERIAL PRIMARY KEY,
    name      VARCHAR(150) NOT NULL,
    category  VARCHAR(50)  NOT NULL,
    size      VARCHAR(20),
    price     NUMERIC(10, 2) NOT NULL
);

-- =================
-- ITEM_INGREDIENTS(Junction Table)
-- =================
CREATE TABLE Item_Ingredients (
    item_id           INTEGER NOT NULL,
    ingredient_id     INTEGER NOT NULL,
    quantity_required NUMERIC(10, 2) NOT NULL,
    PRIMARY KEY (item_id, ingredient_id),
    CONSTRAINT fk_itemingredients_item
        FOREIGN KEY (item_id)
        REFERENCES Menu_Items (item_id)
        ON DELETE CASCADE,
    CONSTRAINT fk_itemingredients_ingredient
        FOREIGN KEY (ingredient_id)
        REFERENCES Ingredients (ingredient_id)
        ON DELETE RESTRICT
);

-- ===========
-- ORDERS
-- ===========
CREATE TABLE Orders (
    order_id        SERIAL PRIMARY KEY,
    customer_id     INTEGER,
    store_id        INTEGER NOT NULL,
    order_timestamp TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    total_amount    NUMERIC(10, 2) NOT NULL,
    status          VARCHAR(50) NOT NULL DEFAULT 'Pending',
    CONSTRAINT fk_orders_customer
        FOREIGN KEY (customer_id)
        REFERENCES Customers (customer_id)
        ON DELETE SET NULL,
    CONSTRAINT fk_orders_store
        FOREIGN KEY (store_id)
        REFERENCES Stores (store_id)
        ON DELETE RESTRICT
);

-- ===========
-- ORDER ITEMS
-- ===========
CREATE TABLE Order_Items (
    order_item_id            SERIAL PRIMARY KEY,
    order_id                 INTEGER NOT NULL,
    item_id                  INTEGER NOT NULL,
    quantity                 INTEGER NOT NULL,
    price_at_time_of_order   NUMERIC(10, 2) NOT NULL,
    CONSTRAINT fk_orderitems_order
        FOREIGN KEY (order_id)
        REFERENCES Orders (order_id)
        ON DELETE CASCADE,
    CONSTRAINT fk_orderitems_item
        FOREIGN KEY (item_id)
        REFERENCES Menu_Items (item_id)
        ON DELETE RESTRICT
);