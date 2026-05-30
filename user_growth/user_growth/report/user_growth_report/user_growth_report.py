# Copyright (c) 2024, Demo and contributors
# For license information, please see license.txt

import frappe
from frappe import _


def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    chart = get_chart(data)
    return columns, data, None, chart


def get_columns():
    return [
        {
            "label": _("Month"),
            "fieldname": "month",
            "fieldtype": "Data",
            "width": 120
        },
        {
            "label": _("Activations"),
            "fieldname": "activations",
            "fieldtype": "Int",
            "width": 120
        },
        {
            "label": _("Churns"),
            "fieldname": "churns",
            "fieldtype": "Int",
            "width": 120
        },
        {
            "label": _("Net Growth"),
            "fieldname": "net_growth",
            "fieldtype": "Int",
            "width": 120
        },
        {
            "label": _("Cumulative Users"),
            "fieldname": "cumulative_users",
            "fieldtype": "Int",
            "width": 150
        }
    ]


def get_data(filters):
    conditions = []
    values = {}

    if filters and filters.get("from_date"):
        conditions.append("event_date >= %(from_date)s")
        values["from_date"] = filters["from_date"]

    if filters and filters.get("to_date"):
        conditions.append("event_date <= %(to_date)s")
        values["to_date"] = filters["to_date"]

    if filters and filters.get("region"):
        conditions.append("region = %(region)s")
        values["region"] = filters["region"]

    if filters and filters.get("service_type"):
        conditions.append("service_type = %(service_type)s")
        values["service_type"] = filters["service_type"]

    if filters and filters.get("channel"):
        conditions.append("channel = %(channel)s")
        values["channel"] = filters["channel"]

    where_clause = " AND ".join(conditions) if conditions else "1=1"

    sql = """
        SELECT
            DATE_FORMAT(event_date, '%%Y-%%m') as month,
            SUM(CASE WHEN event_type = 'Activation' THEN 1 ELSE 0 END) as activations,
            SUM(CASE WHEN event_type = 'Churn' THEN 1 ELSE 0 END) as churns
        FROM `tabUser Service Record`
        WHERE {where_clause}
        GROUP BY DATE_FORMAT(event_date, '%%Y-%%m')
        ORDER BY month ASC
    """.format(where_clause=where_clause)

    results = frappe.db.sql(sql, values, as_dict=True)

    data = []
    cumulative = 0
    for row in results:
        net = (row.activations or 0) - (row.churns or 0)
        cumulative += net
        data.append({
            "month": row.month,
            "activations": row.activations or 0,
            "churns": row.churns or 0,
            "net_growth": net,
            "cumulative_users": cumulative
        })

    return data


def get_chart(data):
    if not data:
        return None

    labels = [d["month"] for d in data]
    activations = [d["activations"] for d in data]
    churns = [d["churns"] for d in data]
    cumulative = [d["cumulative_users"] for d in data]

    return {
        "data": {
            "labels": labels,
            "datasets": [
                {"name": _("Activations"), "values": activations},
                {"name": _("Churns"), "values": churns},
                {"name": _("Cumulative Users"), "values": cumulative}
            ]
        },
        "type": "line",
        "colors": ["#28a745", "#dc3545", "#007bff"]
    }
