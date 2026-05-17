"""
InvoiceForge - Revenue Statistics and Analytics

Provides revenue calculations, trend analysis, and dashboard statistics.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, date

from .database import Database


class StatsEngine:
    """Revenue statistics and analytics engine.

    Provides methods for calculating revenue metrics,
    trends, and breakdowns for the dashboard.
    """

    def __init__(self, db: Database):
        """Initialize the stats engine.

        Args:
            db: Database instance.
        """
        self.db = db

    def get_dashboard_stats(self) -> Dict[str, Any]:
        """Get overview statistics for the dashboard.

        Returns:
            Dictionary with total_revenue, outstanding, overdue,
            total_clients, total_invoices, paid_invoices, etc.
        """
        stats = self.db.get_dashboard_stats()
        stats["monthly_revenue"] = self.get_monthly_revenue()
        return stats

    def get_total_revenue(self) -> float:
        """Get total revenue from all paid invoices.

        Returns:
            Total revenue amount.
        """
        stats = self.db.get_dashboard_stats()
        return stats["total_revenue"]

    def get_outstanding_amount(self) -> float:
        """Get total outstanding amount (unpaid invoices).

        Returns:
            Outstanding amount.
        """
        return self.db.get_outstanding_total()

    def get_overdue_amount(self) -> float:
        """Get total overdue amount.

        Returns:
            Overdue amount.
        """
        return self.db.get_overdue_total()

    def get_revenue_by_period(self, start_date: str, end_date: str) -> float:
        """Get revenue for a specific date range.

        Args:
            start_date: Start date (ISO format).
            end_date: End date (ISO format).

        Returns:
            Revenue amount.
        """
        return self.db.get_revenue_by_period(start_date, end_date)

    def get_monthly_revenue(self, year: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get monthly revenue breakdown.

        Args:
            year: Year to analyze. If None, uses current year.

        Returns:
            List of dicts with 'month' and 'revenue' keys.
            Includes all 12 months (0 for months with no revenue).
        """
        data = self.db.get_monthly_revenue(year)

        # Fill in missing months
        monthly = {d["month"]: d["revenue"] for d in data}
        result = []
        for m in range(1, 13):
            result.append({
                "month": m,
                "month_name": self._month_name(m),
                "revenue": monthly.get(m, 0.0),
            })
        return result

    def get_yearly_revenue(self) -> List[Dict[str, Any]]:
        """Get yearly revenue breakdown.

        Returns:
            List of dicts with 'year' and 'revenue' keys.
        """
        cursor = self.db.conn.cursor()
        cursor.execute(
            """SELECT strftime('%Y', issue_date) as year,
                      COALESCE(SUM(total), 0) as revenue
               FROM invoices
               WHERE status='paid'
               GROUP BY year
               ORDER BY year"""
        )
        return [{"year": int(row["year"]), "revenue": row["revenue"]}
                for row in cursor.fetchall()]

    def get_client_revenue_breakdown(self) -> List[Dict[str, Any]]:
        """Get revenue breakdown by client.

        Returns:
            List of dicts with client_id, client_name, total_revenue.
        """
        return self.db.get_client_revenue()

    def get_revenue_trend(self, months: int = 12) -> List[Dict[str, Any]]:
        """Get revenue trend over the last N months.

        Args:
            months: Number of months to look back.

        Returns:
            List of dicts with 'month', 'month_name', 'revenue'.
        """
        today = date.today()
        result = []

        for i in range(months - 1, -1, -1):
            year = today.year
            month = today.month - i
            while month <= 0:
                month += 12
                year -= 1

            start = f"{year:04d}-{month:02d}-01"
            if month == 12:
                end_year = year + 1
                end_month = 1
            else:
                end_year = year
                end_month = month + 1
            end = f"{end_year:04d}-{end_month:02d}-01"

            revenue = self.db.get_revenue_by_period(start, end)
            result.append({
                "month": month,
                "year": year,
                "month_name": self._month_name(month),
                "revenue": revenue,
            })

        return result

    def get_invoice_status_summary(self) -> Dict[str, int]:
        """Get count of invoices by status.

        Returns:
            Dictionary mapping status to count.
        """
        cursor = self.db.conn.cursor()
        cursor.execute(
            """SELECT status, COUNT(*) as count
               FROM invoices
               GROUP BY status"""
        )
        return {row["status"]: row["count"] for row in cursor.fetchall()}

    def get_top_clients(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Get top clients by revenue.

        Args:
            limit: Maximum number of clients to return.

        Returns:
            List of client dicts sorted by revenue (descending).
        """
        breakdown = self.get_client_revenue_breakdown()
        return [c for c in breakdown if c["total_revenue"] > 0][:limit]

    def get_average_invoice_value(self) -> float:
        """Get average invoice value for paid invoices.

        Returns:
            Average invoice total.
        """
        cursor = self.db.conn.cursor()
        cursor.execute(
            """SELECT COALESCE(AVG(total), 0) as avg_val
               FROM invoices
               WHERE status='paid'"""
        )
        row = cursor.fetchone()
        return round(row["avg_val"], 2) if row else 0.0

    @staticmethod
    def _month_name(month: int) -> str:
        """Get the name of a month.

        Args:
            month: Month number (1-12).

        Returns:
            Month name string.
        """
        names = [
            "", "January", "February", "March", "April",
            "May", "June", "July", "August",
            "September", "October", "November", "December"
        ]
        return names[month] if 1 <= month <= 12 else ""
