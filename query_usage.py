#!/usr/bin/env python3
"""
Product Usage Data Query Tool

This script provides easy-to-use functions to query the product usage dataset.
Perfect for product managers and CSMs to analyze feature adoption and usage patterns.
"""

import pandas as pd
from datetime import datetime
from typing import List, Optional


class UsageAnalyzer:
    """Analyzes product usage data for customers and features."""

    def __init__(self, data_dir: str = "."):
        """Initialize the analyzer by loading all data files."""
        self.customers = pd.read_csv(f"{data_dir}/customers.csv")
        self.features = pd.read_csv(f"{data_dir}/features.csv")
        self.events = pd.read_csv(f"{data_dir}/usage_events.csv")
        self.summary = pd.read_csv(f"{data_dir}/usage_summary.csv")
        self.flattened = pd.read_csv(f"{data_dir}/flattened_usage_data.csv")

        # Convert timestamp to datetime
        self.events['timestamp'] = pd.to_datetime(self.events['timestamp'])

    def get_customer_features(self, customer_name: str) -> pd.DataFrame:
        """
        Get all features used by a specific customer.

        Args:
            customer_name: Name of the customer (e.g., "Acme Co")

        Returns:
            DataFrame with feature usage details for the customer
        """
        result = self.summary[self.summary['customer_name'] == customer_name].copy()
        result = result.sort_values('total_events', ascending=False)
        return result[['feature_name', 'category', 'total_events', 'total_usage_minutes',
                      'unique_users', 'last_used_date', 'adoption_status']]

    def get_feature_customers(self, feature_name: str) -> pd.DataFrame:
        """
        Get all customers using a specific feature.

        Args:
            feature_name: Name of the feature (e.g., "Dashboard")

        Returns:
            DataFrame with customer usage details for the feature
        """
        result = self.summary[self.summary['feature_name'] == feature_name].copy()
        result = result.sort_values('total_events', ascending=False)
        return result[['customer_name', 'plan_tier', 'total_events', 'total_usage_minutes',
                      'unique_users', 'adoption_status']]

    def compare_customers(self) -> pd.DataFrame:
        """
        Compare feature usage across all customers.

        Returns:
            Pivot table showing feature adoption by customer
        """
        comparison = self.summary.pivot_table(
            index='feature_name',
            columns='customer_name',
            values='total_events',
            fill_value=0
        )
        comparison['Total Usage'] = comparison.sum(axis=1)
        comparison = comparison.sort_values('Total Usage', ascending=False)
        return comparison

    def get_feature_categories_by_customer(self, customer_name: str) -> pd.DataFrame:
        """
        Get feature usage grouped by category for a customer.

        Args:
            customer_name: Name of the customer

        Returns:
            DataFrame with category-level usage metrics
        """
        customer_data = self.summary[self.summary['customer_name'] == customer_name].copy()

        # Merge with features to get categories
        customer_data = customer_data.merge(
            self.features[['feature_id', 'category']],
            on='feature_id'
        )

        category_stats = customer_data.groupby('category').agg({
            'total_events': 'sum',
            'total_usage_minutes': 'sum',
            'feature_name': 'count'
        }).rename(columns={'feature_name': 'features_used'})

        return category_stats.sort_values('total_events', ascending=False)

    def get_most_active_features(self, top_n: int = 10) -> pd.DataFrame:
        """
        Get the most actively used features across all customers.

        Args:
            top_n: Number of top features to return

        Returns:
            DataFrame with top features by usage
        """
        feature_usage = self.summary.groupby('feature_name').agg({
            'total_events': 'sum',
            'total_usage_minutes': 'sum',
            'customer_name': 'count'
        }).rename(columns={'customer_name': 'num_customers'})

        feature_usage = feature_usage.sort_values('total_events', ascending=False)
        return feature_usage.head(top_n)

    def get_customer_activity_timeline(self, customer_name: str,
                                      feature_name: Optional[str] = None) -> pd.DataFrame:
        """
        Get timeline of usage events for a customer.

        Args:
            customer_name: Name of the customer
            feature_name: Optional - filter by specific feature

        Returns:
            DataFrame with event timeline
        """
        customer_id = self.customers[self.customers['customer_name'] == customer_name]['customer_id'].iloc[0]
        events = self.events[self.events['customer_id'] == customer_id].copy()

        if feature_name:
            feature_id = self.features[self.features['feature_name'] == feature_name]['feature_id'].iloc[0]
            events = events[events['feature_id'] == feature_id]

        # Merge with feature names
        events = events.merge(
            self.features[['feature_id', 'feature_name']],
            on='feature_id'
        )

        return events[['timestamp', 'feature_name', 'user_email',
                      'session_duration_minutes', 'action_type']].sort_values('timestamp')

    def get_underutilized_features(self, customer_name: str) -> pd.DataFrame:
        """
        Get features available to customer but not being used.

        Args:
            customer_name: Name of the customer

        Returns:
            DataFrame with features customer should be using based on their plan
        """
        customer = self.customers[self.customers['customer_name'] == customer_name].iloc[0]
        plan_tier = customer['plan_tier']

        # Get all available features for this plan
        plan_hierarchy = {'Business': ['All', 'Professional+', 'Business+'],
                         'Professional': ['All', 'Professional+'],
                         'Enterprise': ['All', 'Professional+', 'Business+', 'Enterprise'],
                         'All': ['All']}

        available_features = self.features[
            self.features['plan_availability'].isin(plan_hierarchy.get(plan_tier, ['All']))
        ]

        # Get features customer is actually using
        used_features = self.summary[
            self.summary['customer_name'] == customer_name
        ]['feature_id'].tolist()

        # Find the difference
        unused = available_features[~available_features['feature_id'].isin(used_features)]

        return unused[['feature_name', 'category', 'description']]

    def get_ai_feature_adoption(self) -> pd.DataFrame:
        """
        Get AI feature adoption metrics across all customers.

        Returns:
            DataFrame with AI feature usage by customer
        """
        ai_features = self.flattened[self.flattened['feature_category'] == 'AI'].copy()

        summary = ai_features.groupby(['customer_name', 'plan_tier']).agg({
            'feature_name': 'count',
            'total_events': 'sum',
            'total_usage_minutes': 'sum',
            'unique_users': 'sum'
        }).rename(columns={
            'feature_name': 'ai_features_used',
            'total_events': 'total_ai_events',
            'total_usage_minutes': 'total_ai_minutes',
            'unique_users': 'total_ai_users'
        })

        return summary.sort_values('total_ai_events', ascending=False)

    def get_ai_features_by_customer(self, customer_name: str) -> pd.DataFrame:
        """
        Get AI feature usage for a specific customer.

        Args:
            customer_name: Name of the customer

        Returns:
            DataFrame with AI features used by the customer
        """
        ai_data = self.flattened[
            (self.flattened['customer_name'] == customer_name) &
            (self.flattened['feature_category'] == 'AI')
        ].copy()

        return ai_data[[
            'feature_name', 'feature_description', 'total_events',
            'total_usage_minutes', 'unique_users', 'last_used_date', 'adoption_status'
        ]].sort_values('total_events', ascending=False)

    def compare_ai_vs_traditional_features(self) -> pd.DataFrame:
        """
        Compare AI feature usage vs traditional features across all customers.

        Returns:
            DataFrame comparing AI vs non-AI feature adoption
        """
        self.flattened['is_ai'] = self.flattened['feature_category'] == 'AI'

        comparison = self.flattened.groupby(['customer_name', 'is_ai']).agg({
            'feature_name': 'count',
            'total_events': 'sum',
            'total_usage_minutes': 'sum'
        }).rename(columns={
            'feature_name': 'features_count',
            'total_events': 'events',
            'total_usage_minutes': 'minutes'
        })

        comparison = comparison.unstack(fill_value=0)
        comparison.columns = [f'{col[0]}_{("ai" if col[1] else "traditional")}'
                             for col in comparison.columns]

        return comparison

    def get_ai_feature_timeline(self, customer_name: Optional[str] = None) -> pd.DataFrame:
        """
        Get timeline of AI feature usage events.

        Args:
            customer_name: Optional customer name to filter by

        Returns:
            DataFrame with AI feature usage timeline
        """
        # Filter for AI features
        ai_feature_ids = self.features[self.features['category'] == 'AI']['feature_id'].tolist()
        ai_events = self.events[self.events['feature_id'].isin(ai_feature_ids)].copy()

        if customer_name:
            customer_id = self.customers[self.customers['customer_name'] == customer_name]['customer_id'].iloc[0]
            ai_events = ai_events[ai_events['customer_id'] == customer_id]

        # Merge with customer and feature names
        ai_events = ai_events.merge(
            self.customers[['customer_id', 'customer_name']], on='customer_id'
        ).merge(
            self.features[['feature_id', 'feature_name']], on='feature_id'
        )

        return ai_events[['timestamp', 'customer_name', 'feature_name', 'user_email',
                         'session_duration_minutes', 'action_type']].sort_values('timestamp')

    def get_ai_adoption_report(self) -> str:
        """
        Generate a comprehensive AI adoption report.

        Returns:
            Formatted text report on AI feature adoption
        """
        ai_adoption = self.get_ai_feature_adoption()
        total_ai_features = len(self.features[self.features['category'] == 'AI'])

        report = f"""
========================================
AI FEATURE ADOPTION REPORT
========================================

Total AI Features Available: {total_ai_features}

AI Adoption by Customer:
{ai_adoption.to_string()}

Detailed AI Feature Usage:
"""

        for customer in self.customers['customer_name']:
            customer_ai = self.get_ai_features_by_customer(customer)
            if len(customer_ai) > 0:
                report += f"\n{customer}:"
                report += f"\n  - AI Features Used: {len(customer_ai)}"
                report += f"\n  - Total AI Events: {customer_ai['total_events'].sum()}"
                report += f"\n  - Total AI Minutes: {customer_ai['total_usage_minutes'].sum()}"
                report += f"\n  - Features: {', '.join(customer_ai['feature_name'].tolist())}\n"
            else:
                report += f"\n{customer}: No AI features used yet\n"

        # Get recent AI activity
        recent_ai = self.get_ai_feature_timeline()
        if len(recent_ai) > 0:
            report += f"\nMost Recent AI Activity:\n"
            report += recent_ai.tail(5).to_string()

        report += "\n\n========================================\n"

        return report

    def generate_customer_report(self, customer_name: str) -> str:
        """
        Generate a comprehensive usage report for a customer.

        Args:
            customer_name: Name of the customer

        Returns:
            Formatted text report
        """
        customer = self.customers[self.customers['customer_name'] == customer_name].iloc[0]
        features_used = self.get_customer_features(customer_name)
        categories = self.get_feature_categories_by_customer(customer_name)

        report = f"""
========================================
USAGE REPORT: {customer_name}
========================================

Customer Details:
- Plan Tier: {customer['plan_tier']}
- Monthly Active Users: {customer['monthly_active_users']}
- Contract Value: ${customer['contract_value']:,}
- Signup Date: {customer['signup_date']}

Overall Usage:
- Total Features Used: {len(features_used)}
- Total Events: {features_used['total_events'].sum()}
- Total Usage Time: {features_used['total_usage_minutes'].sum()} minutes

Usage by Category:
{categories.to_string()}

Top 5 Most Used Features:
{features_used.head()[['feature_name', 'total_events', 'total_usage_minutes']].to_string()}

Active Features (used in last 7 days):
{features_used[features_used['adoption_status'] == 'Active']['feature_name'].tolist()}

========================================
"""
        return report


def main():
    """Example usage of the UsageAnalyzer."""
    analyzer = UsageAnalyzer()

    print("=" * 60)
    print("PRODUCT USAGE ANALYSIS")
    print("=" * 60)

    # Example queries
    customers = ["Acme Co", "Mike's Crab Shack", "Joe's Supply Co"]

    for customer in customers:
        print(f"\n{'='*60}")
        print(f"Features used by {customer}:")
        print(f"{'='*60}")
        features = analyzer.get_customer_features(customer)
        print(features.to_string())
        print(f"\nTotal features used: {len(features)}")
        print(f"Total events: {features['total_events'].sum()}")

    print(f"\n\n{'='*60}")
    print("CUSTOMER COMPARISON")
    print(f"{'='*60}")
    comparison = analyzer.compare_customers()
    print(comparison)

    print(f"\n\n{'='*60}")
    print("MOST POPULAR FEATURES")
    print(f"{'='*60}")
    popular = analyzer.get_most_active_features(5)
    print(popular)

    # Generate detailed report for one customer
    print("\n" + analyzer.generate_customer_report("Acme Co"))

    # AI Feature Analysis
    print(f"\n\n{'='*60}")
    print("AI FEATURE ADOPTION ANALYSIS")
    print(f"{'='*60}")
    ai_adoption = analyzer.get_ai_feature_adoption()
    print(ai_adoption)

    print(f"\n\n{'='*60}")
    print("AI VS TRADITIONAL FEATURES COMPARISON")
    print(f"{'='*60}")
    ai_comparison = analyzer.compare_ai_vs_traditional_features()
    print(ai_comparison)

    # Generate AI adoption report
    print("\n" + analyzer.get_ai_adoption_report())


if __name__ == "__main__":
    main()
