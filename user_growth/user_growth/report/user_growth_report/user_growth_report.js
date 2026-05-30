// Copyright (c) 2024, Demo and contributors
// For license information, please see license.txt

frappe.query_reports["User Growth Report"] = {
    "filters": [
        {
            "fieldname": "from_date",
            "label": __("From Date"),
            "fieldtype": "Date",
            "default": frappe.datetime.add_months(frappe.datetime.get_today(), -12)
        },
        {
            "fieldname": "to_date",
            "label": __("To Date"),
            "fieldtype": "Date",
            "default": frappe.datetime.get_today()
        },
        {
            "fieldname": "region",
            "label": __("Region"),
            "fieldtype": "Select",
            "options": "\n华东\n华南\n华北\n华中\n西南\n西北"
        },
        {
            "fieldname": "service_type",
            "label": __("Service Type"),
            "fieldtype": "Select",
            "options": "\nBasic\nPro\nEnterprise"
        },
        {
            "fieldname": "channel",
            "label": __("Channel"),
            "fieldtype": "Select",
            "options": "\n线上广告\n自然搜索\n推荐\n线下活动"
        }
    ]
};
