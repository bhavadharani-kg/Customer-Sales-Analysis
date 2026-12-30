
const API_URL = "";

async function loadDashboard() {
    try {
        // Load summary information
        const summaryResponse = await fetch(`${API_URL}/summary`);
        if (!summaryResponse.ok) throw new Error("Summary API failed");
        const summary = await summaryResponse.json();

        document.getElementById("revenue").textContent =
            "₹" + summary.total_revenue.toLocaleString("en-IN");

        document.getElementById("orders").textContent =
            summary.total_orders.toLocaleString("en-IN");

        document.getElementById("customers-count").textContent =
            summary.total_customers.toLocaleString("en-IN");

        document.getElementById("average").textContent =
            "₹" + summary.average_order_value.toLocaleString("en-IN");

        // Load monthly revenue
        const monthlyResponse = await fetch(`${API_URL}/monthly`);
        if (!monthlyResponse.ok) throw new Error("Monthly API failed");
        const monthlyData = await monthlyResponse.json();

        const monthNames = [
            "January", "February", "March", "April",
            "May", "June", "July", "August",
            "September", "October", "November", "December"
        ];

        new Chart(document.getElementById("monthlyChart"), {
            type: "bar",
            data: {
                labels: monthlyData.map(item =>
                    monthNames[item.month_number - 1]
                ),
                datasets: [{
                    label: "Monthly Revenue (₹)",
                    data: monthlyData.map(item => item.revenue),
                    backgroundColor: "#3b82f6",
                    borderRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false
            }
        });

        // Load category sales
        const categoryResponse = await fetch(`${API_URL}/categories`);
        if (!categoryResponse.ok) throw new Error("Category API failed");
        const categoryData = await categoryResponse.json();

        new Chart(document.getElementById("categoryChart"), {
            type: "doughnut",
            data: {
                labels: categoryData.map(item => item.category),
                datasets: [{
                    data: categoryData.map(item => item.revenue),
                    backgroundColor: [
                        "#2563eb", "#0ea5e9", "#14b8a6", "#f59e0b"
                    ]
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false
            }
        });

        // Load top 10 customers
        const customerResponse = await fetch(`${API_URL}/customers`);
        if (!customerResponse.ok) throw new Error("Customer API failed");
        const customerData = await customerResponse.json();

        new Chart(document.getElementById("customerChart"), {
            type: "bar",
            data: {
                labels: customerData.map(item =>
                    "Customer " + item.customer_id
                ),
                datasets: [{
                    label: "Total Spending (₹)",
                    data: customerData.map(item => item.total_spending),
                    backgroundColor: "#0d9488",
                    borderRadius: 6
                }]
            },
            options: {
                indexAxis: "y",
                responsive: true,
                maintainAspectRatio: false
            }
        });

    } catch (error) {
        console.error("Dashboard loading error:", error);
        document.querySelector(".main-content").insertAdjacentHTML(
            "afterbegin",
            '<p style="color:red">Unable to load dashboard data. Please check the API connection.</p>'
        );
    }
}

loadDashboard();
