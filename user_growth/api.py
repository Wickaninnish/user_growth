# Copyright (c) 2024, Demo and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import nowdate, getdate, add_months


@frappe.whitelist()
def get_dashboard_data():
    """获取大屏所需的所有聚合数据"""
    today = getdate(nowdate())
    current_month_start = today.replace(day=1)
    
    # 总用户数 = 所有 Activation - 所有 Churn
    total_activations = frappe.db.count("User Service Record", {"event_type": "Activation"})
    total_churns = frappe.db.count("User Service Record", {"event_type": "Churn"})
    total_users = total_activations - total_churns

    # 本月新增
    month_activations = frappe.db.count("User Service Record", {
        "event_type": "Activation",
        "event_date": [">=", current_month_start]
    })

    # 本月流失
    month_churns = frappe.db.count("User Service Record", {
        "event_type": "Churn",
        "event_date": [">=", current_month_start]
    })

    # 净增长率
    growth_rate = 0
    if total_users > 0:
        growth_rate = round((month_activations - month_churns) / total_users * 100, 1)

    # 月度趋势数据（最近12个月）
    monthly_trend = frappe.db.sql("""
        SELECT
            DATE_FORMAT(event_date, '%%Y-%%m') as month,
            SUM(CASE WHEN event_type = 'Activation' THEN 1 ELSE 0 END) as activations,
            SUM(CASE WHEN event_type = 'Churn' THEN 1 ELSE 0 END) as churns
        FROM `tabUser Service Record`
        WHERE event_date >= %(start_date)s
        GROUP BY DATE_FORMAT(event_date, '%%Y-%%m')
        ORDER BY month ASC
    """, {"start_date": add_months(today, -12)}, as_dict=True)

    # 地区分布
    region_distribution = frappe.db.sql("""
        SELECT
            region,
            SUM(CASE WHEN event_type = 'Activation' THEN 1 ELSE 0 END) -
            SUM(CASE WHEN event_type = 'Churn' THEN 1 ELSE 0 END) as user_count
        FROM `tabUser Service Record`
        GROUP BY region
        ORDER BY user_count DESC
    """, as_dict=True)

    # 渠道对比
    channel_stats = frappe.db.sql("""
        SELECT
            channel,
            COUNT(*) as total,
            SUM(CASE WHEN event_type = 'Activation' THEN 1 ELSE 0 END) as activations,
            SUM(CASE WHEN event_type = 'Churn' THEN 1 ELSE 0 END) as churns
        FROM `tabUser Service Record`
        WHERE channel IS NOT NULL AND channel != ''
        GROUP BY channel
    """, as_dict=True)

    return {
        "kpi": {
            "total_users": total_users,
            "month_activations": month_activations,
            "month_churns": month_churns,
            "growth_rate": growth_rate
        },
        "monthly_trend": monthly_trend,
        "region_distribution": region_distribution,
        "channel_stats": channel_stats
    }
