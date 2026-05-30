frappe.pages['user-growth-dashboard'].on_page_load = function(wrapper) {
    var page = frappe.ui.make_app_page({
        parent: wrapper,
        title: 'User Growth Dashboard',
        single_column: true
    });

    // Load HTML template
    $(frappe.render_template('user_growth_dashboard')).appendTo(page.body);

    // Fetch data and render
    load_dashboard_data(page);
};

function load_dashboard_data(page) {
    frappe.call({
        method: 'user_growth.api.get_dashboard_data',
        callback: function(r) {
            if (r.message) {
                render_kpi(r.message.kpi);
                render_trend_chart(r.message.monthly_trend);
                render_region_chart(r.message.region_distribution);
                render_channel_chart(r.message.channel_stats);
            }
        }
    });
}

function render_kpi(kpi) {
    $('#total-users').text(kpi.total_users.toLocaleString());
    $('#month-activations').text('+' + kpi.month_activations);
    $('#month-churns').text('-' + kpi.month_churns);
    $('#growth-rate').text(kpi.growth_rate + '%');
}

function render_trend_chart(data) {
    if (!data || data.length === 0) return;

    var labels = data.map(function(d) { return d.month; });
    var activations = data.map(function(d) { return d.activations; });
    var churns = data.map(function(d) { return d.churns; });

    // Calculate cumulative
    var cumulative = [];
    var sum = 0;
    data.forEach(function(d) {
        sum += (d.activations - d.churns);
        cumulative.push(sum);
    });

    new frappe.Chart('#trend-chart', {
        title: '',
        data: {
            labels: labels,
            datasets: [
                { name: '新增用户', values: activations, chartType: 'bar' },
                { name: '流失用户', values: churns, chartType: 'bar' },
                { name: '累计净增长', values: cumulative, chartType: 'line' }
            ]
        },
        type: 'axis-mixed',
        height: 300,
        colors: ['#00e676', '#ff5252', '#00d4ff'],
        axisOptions: {
            xAxisMode: 'tick',
            xIsSeries: true
        },
        barOptions: {
            stacked: false,
            spaceRatio: 0.4
        }
    });
}

function render_region_chart(data) {
    if (!data || data.length === 0) return;

    var labels = data.map(function(d) { return d.region; });
    var values = data.map(function(d) { return d.user_count; });

    new frappe.Chart('#region-chart', {
        title: '',
        data: {
            labels: labels,
            datasets: [
                { name: '用户数', values: values }
            ]
        },
        type: 'pie',
        height: 280,
        colors: ['#00d4ff', '#00e676', '#ffab40', '#ff5252', '#ab47bc', '#26c6da']
    });
}

function render_channel_chart(data) {
    if (!data || data.length === 0) return;

    var labels = data.map(function(d) { return d.channel; });
    var activations = data.map(function(d) { return d.activations; });
    var churns = data.map(function(d) { return d.churns; });

    new frappe.Chart('#channel-chart', {
        title: '',
        data: {
            labels: labels,
            datasets: [
                { name: '获客', values: activations },
                { name: '流失', values: churns }
            ]
        },
        type: 'bar',
        height: 280,
        colors: ['#00e676', '#ff5252'],
        barOptions: {
            spaceRatio: 0.3
        }
    });
}
