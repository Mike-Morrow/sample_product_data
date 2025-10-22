# Product Usage Dataset

A comprehensive sample dataset for analyzing SaaS product feature adoption and usage patterns across multiple customers.

## Overview

This dataset simulates product usage data for a fictional SaaS platform, tracking how three different customers use various product features over time. It's designed for product managers, customer success managers, and data analysts to practice querying and analyzing feature adoption metrics.

## Dataset Files

### 1. customers.csv
Contains customer account information and metadata.

**Fields:**
- `customer_id`: Unique customer identifier
- `customer_name`: Company name
- `industry`: Business sector
- `plan_tier`: Subscription level (Business, Professional, Enterprise)
- `signup_date`: When customer joined
- `monthly_active_users`: Number of active users
- `contract_value`: Annual contract value in USD

**Customers:**
- **Acme Co**: Large manufacturing company (Enterprise plan, 150 users)
- **Mike's Crab Shack**: Small restaurant chain (Professional plan, 25 users)
- **Joe's Supply Co**: Mid-size wholesale distributor (Business plan, 60 users)

### 2. features.csv
Catalog of all product features available.

**Fields:**
- `feature_id`: Unique feature identifier
- `feature_name`: Human-readable feature name
- `category`: Feature category (Analytics, Administration, Integration, etc.)
- `plan_availability`: Which plans can access this feature
- `description`: Brief description of the feature

**Categories:**
- Analytics: Dashboards, reports, data export, real-time analytics
- Administration: User management, roles, SSO, audit logs
- Integration: API, webhooks, third-party connections
- Communication: Notifications, alerts
- Customization: Branding, white-label options
- Collaboration: Team features, commenting
- Automation: Scheduled reports, automated processes
- Operations: Backup, recovery

### 3. usage_events.csv
Detailed log of every feature usage event.

**Fields:**
- `event_id`: Unique event identifier
- `customer_id`: Which customer generated the event
- `feature_id`: Which feature was used
- `user_email`: Email of the user who performed the action
- `timestamp`: When the event occurred
- `session_duration_minutes`: How long the session lasted
- `action_type`: Type of action (view, create, configure, etc.)

**Contains 100 events** spanning October 1-16, 2024

### 4. usage_summary.csv
Aggregated view of feature usage by customer.

**Fields:**
- `customer_id` & `customer_name`: Customer identifiers
- `feature_id` & `feature_name`: Feature identifiers
- `total_events`: Number of times feature was used
- `total_usage_minutes`: Total time spent in feature
- `unique_users`: Number of different users who used the feature
- `last_used_date`: Most recent usage date
- `adoption_status`: Active, Moderate, or Low adoption

## Quick Start

### Using Python (Recommended)

The included `query_usage.py` script provides a complete analysis toolkit:

```bash
# Install pandas if needed
pip install pandas

# Run the analysis script
python query_usage.py
```

### Example Queries

```python
from query_usage import UsageAnalyzer

# Initialize analyzer
analyzer = UsageAnalyzer()

# Get all features used by a specific customer
acme_features = analyzer.get_customer_features("Acme Co")

# See which customers use a specific feature
dashboard_users = analyzer.get_feature_customers("Dashboard")

# Compare feature usage across all customers
comparison = analyzer.compare_customers()

# Find features customer should be using but isn't
unused = analyzer.get_underutilized_features("Mike's Crab Shack")

# Generate comprehensive customer report
report = analyzer.generate_customer_report("Joe's Supply Co")
print(report)
```

### Common Analysis Questions

**Q: What features has Acme Co used?**
```python
analyzer.get_customer_features("Acme Co")
```

**Q: Which customers are using the API?**
```python
analyzer.get_feature_customers("API Access")
```

**Q: What are the most popular features?**
```python
analyzer.get_most_active_features(10)
```

**Q: How is Mike's Crab Shack using features by category?**
```python
analyzer.get_feature_categories_by_customer("Mike's Crab Shack")
```

**Q: What features is Joe's Supply Co not using?**
```python
analyzer.get_underutilized_features("Joe's Supply Co")
```

**Q: Show me the timeline of feature usage for a customer**
```python
analyzer.get_customer_activity_timeline("Acme Co")
# Or filter by specific feature:
analyzer.get_customer_activity_timeline("Acme Co", "Dashboard")
```

## Key Insights

### Feature Adoption by Customer

**Acme Co (Enterprise):**
- Heavy user of enterprise features (SSO, Custom Branding, Audit Logs)
- Strong adoption of analytics features (Real-time Analytics, Custom Reports)
- Most active with 11 different features used
- Total: 31 events, 1,705 minutes of usage

**Mike's Crab Shack (Professional):**
- Focus on basic features and mobile access
- Good adoption of collaboration features
- Exploring integrations (Slack, third-party)
- Total: 11 features, 37 events, 600 minutes

**Joe's Supply Co (Business):**
- Heavy API and integration usage (webhooks, API access)
- Strong technical team leveraging automation
- Regular use of data export and scheduled reports
- Total: 8 features, 33 events, 1,100 minutes

### Most Popular Features
1. **Dashboard** - Used by all customers, 30 total events
2. **API Access** - 7 events (Joe's Supply Co is power user)
3. **Custom Reports** - 9 events across Acme and Joe's
4. **Email Notifications** - 4 events (Mike's Crab Shack)
5. **Real-time Analytics** - 4 events (Acme Co exclusive)

## Use Cases

This dataset is perfect for:

- **Product Manager Analysis**: Identify which features drive engagement, find underutilized features
- **Customer Success**: Track customer health, identify expansion opportunities
- **Sales Engineering**: Demonstrate product value with usage metrics
- **Data Analysis Practice**: Learn pandas, SQL, or BI tool queries
- **Dashboard Development**: Build sample analytics dashboards
- **Machine Learning**: Train models to predict churn, feature adoption, or upgrades

## Schema Relationships

```
customers.csv
    |
    | (customer_id)
    |
    +-- usage_events.csv -- (feature_id) -- features.csv
    |
    +-- usage_summary.csv -- (feature_id) -- features.csv
```

## Data Generation Notes

- Events are distributed across October 1-16, 2024
- Usage patterns reflect realistic SaaS behavior:
  - Enterprise customers use more advanced features
  - Smaller customers focus on core features
  - Technical customers leverage integrations
  - All customers use the dashboard regularly
- Session durations vary by feature complexity
- Multiple users per organization show team adoption

## Requirements

- Python 3.7+
- pandas library for analysis

## License

This is sample data for educational and demonstration purposes. Feel free to use, modify, and distribute.

## Contributing

This dataset can be extended with:
- Additional customers
- More features
- Longer time periods
- Customer support tickets
- Financial data (MRR, churn)
- User sentiment scores
- Product feedback

## Questions?

This dataset is designed to answer questions like:
- Which features are most popular across all customers?
- What is each customer's feature adoption rate?
- Are customers using features appropriate for their plan tier?
- Which features drive the most engagement time?
- What's the usage trend over time?
- Which customers might be good candidates for upselling?
- What features are underutilized and might need better documentation?

Run `python query_usage.py` to see example analyses!
