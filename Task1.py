import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

sns.set(style="whitegrid")

# Load dataset
dataset_path = Path(__file__).with_name("Global_Superstore2.csv")
df = pd.read_csv(dataset_path, encoding="latin1")

# Display first records
print(df.head())

# Dataset information
df.info()

# Missing values
print(df.isnull().sum())

# Summary statistics
print(df.describe())

# Number of rows and columns
print(df.shape)
# Task A.1 Exploratory Data Analysis
# sales distribution
plt.figure(figsize=(10, 6))
sns.histplot(df['Sales'], bins=30, kde=True)
plt.title("Sales Distribution")
plt.xlabel("Sales")
plt.ylabel("Frequency")
plt.xticks(rotation=45)
plt.show()

# profit distribution
plt.figure(figsize=(10, 6))
sns.histplot(df['Profit'], bins=30, kde=True)
plt.title("Profit Distribution")
plt.xlabel("Profit")
plt.ylabel("Frequency")
plt.xticks(rotation=45)
plt.show()

# Sales by category
plt.figure(figsize=(10, 6))
sns.boxplot(x='Category', y='Sales', data=df)
plt.title("Sales by Category")
plt.xlabel("Category")
plt.ylabel("Sales")
plt.xticks(rotation=45)
plt.show()

#sales by Region
plt.figure(figsize=(10, 6))
sns.boxplot(x='Region', y='Sales', data=df)
plt.title("Sales by Region")
plt.xlabel("Region")
plt.ylabel("Sales")
plt.xticks(rotation=45)
plt.show()

#Correlation heatmap
# select the numeric features
numeric_features = df.select_dtypes(include=[np.number])
plt.figure(figsize=(12, 8))
sns.heatmap(numeric_features.corr(), annot=True, cmap='coolwarm', fmt=".2f")
plt.title("Correlation Heatmap")
plt.xticks(rotation=45)
plt.show()

#Task A.2 Time Series Analysis
# convert date to dattime formart
df['Order Date'] = pd.to_datetime(df['Order Date'])
# Monthly sales trend
monthly_sales = df.groupby(df['Order Date'].dt.to_period('M'))['Sales'].sum().reset_index()
monthly_sales['Order Date'] = monthly_sales['Order Date'].dt.to_timestamp()
plt.figure(figsize=(12, 6))
sns.lineplot(x='Order Date', y='Sales', data=monthly_sales)
plt.title("Monthly Sales Trend")
plt.xlabel("Date")
plt.ylabel("Sales")
plt.xticks(rotation=45)
plt.show()


# Task A.3 Data Distribution Analysis
# Boxplot plot for sales
plt.figure(figsize=(10, 6))
sns.boxplot(y='Sales', data=df)
plt.title("Boxplot of Sales")
plt.xlabel("Sales")
plt.xticks(rotation=45)
plt.show()
#Density plot for profit
plt.figure(figsize=(10, 6))
sns.kdeplot(df['Profit'], shade=True)
plt.title("Density Plot of Profit")
plt.xlabel("Profit")
plt.xticks(rotation=45)
plt.show()

#Violin plot for sales by category
plt.figure(figsize=(10, 6))
sns.violinplot(x='Category', y='Sales', data=df)
plt.title("Violin Plot of Sales by Category")
plt.xlabel("Category")
plt.xticks(rotation=45)
plt.show()


# Task A.4 Conditional Analysis
#Geographic Visualization
region_sales = (
    df.groupby("Region")["Sales"]
    .sum()
    .sort_values(ascending=False)
)

plt.figure(figsize=(10,5))

region_sales.plot(kind="bar")

plt.title("Total Sales by Region")

plt.ylabel("Sales")

plt.xticks(rotation=45)
plt.show()

# Country Sales
country_sales = (
    df.groupby("Country")["Sales"]
    .sum()
    .sort_values(ascending=False)
)

plt.figure(figsize=(12,6))

country_sales.head(15).plot(kind="bar")

plt.title("Top 15 Countries by Sales")

plt.ylabel("Sales")

plt.xticks(rotation=45)
plt.show()

# Scatter Plot
plt.figure(figsize=(8,6))

sns.scatterplot(
    data=df,
    x="Sales",
    y="Profit",
    hue="Category"
)

plt.title("Sales vs Profit")

plt.xticks(rotation=45)
plt.show()