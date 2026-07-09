"""
InvoiceForge - Web Dashboard

Complete single-page web dashboard embedded as Python string constants.
Provides a modern, responsive UI for managing invoices and clients.
No external dependencies - all CSS and JS are inline.
"""

# HTML template for the dashboard
DASHBOARD_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>InvoiceForge - Invoice Management</title>
<style>
:root {
  --primary: #1a73e8;
  --primary-dark: #1557b0;
  --primary-light: #e8f0fe;
  --success: #34a853;
  --warning: #fbbc04;
  --danger: #ea4335;
  --gray-50: #f8f9fa;
  --gray-100: #f1f3f4;
  --gray-200: #e8eaed;
  --gray-300: #dadce0;
  --gray-500: #9aa0a6;
  --gray-700: #5f6368;
  --gray-900: #202124;
  --white: #ffffff;
  --shadow: 0 1px 3px rgba(0,0,0,0.12), 0 1px 2px rgba(0,0,0,0.08);
  --shadow-lg: 0 4px 12px rgba(0,0,0,0.15);
  --radius: 8px;
}

* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: var(--gray-50); color: var(--gray-900); line-height: 1.6; }

/* Layout */
.app { display: flex; min-height: 100vh; }
.sidebar { width: 240px; background: var(--gray-900); color: var(--white); padding: 0; position: fixed; top: 0; left: 0; bottom: 0; z-index: 100; transition: transform 0.3s; }
.sidebar-header { padding: 20px; border-bottom: 1px solid rgba(255,255,255,0.1); }
.sidebar-header h1 { font-size: 20px; font-weight: 700; color: var(--primary); }
.sidebar-header p { font-size: 11px; color: var(--gray-500); margin-top: 2px; }
.sidebar nav { padding: 12px 0; }
.sidebar nav a { display: flex; align-items: center; padding: 10px 20px; color: var(--gray-300); text-decoration: none; font-size: 14px; transition: all 0.2s; cursor: pointer; }
.sidebar nav a:hover, .sidebar nav a.active { background: rgba(26,115,232,0.15); color: var(--primary); }
.sidebar nav a .icon { margin-right: 10px; font-size: 16px; width: 20px; text-align: center; }
.main { margin-left: 240px; flex: 1; padding: 24px 32px; max-width: 1200px; }

/* Top bar */
.topbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; }
.topbar h2 { font-size: 22px; font-weight: 600; }
.topbar-actions { display: flex; gap: 8px; }

/* Cards */
.card { background: var(--white); border-radius: var(--radius); box-shadow: var(--shadow); padding: 20px; margin-bottom: 16px; }
.card-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.card-header h3 { font-size: 16px; font-weight: 600; }

/* Stats grid */
.stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin-bottom: 24px; }
.stat-card { background: var(--white); border-radius: var(--radius); box-shadow: var(--shadow); padding: 20px; }
.stat-card .label { font-size: 12px; color: var(--gray-500); text-transform: uppercase; letter-spacing: 0.5px; }
.stat-card .value { font-size: 28px; font-weight: 700; margin-top: 4px; }
.stat-card .value.revenue { color: var(--success); }
.stat-card .value.outstanding { color: var(--warning); }
.stat-card .value.overdue { color: var(--danger); }
.stat-card .value.info { color: var(--primary); }

/* Buttons */
.btn { display: inline-flex; align-items: center; padding: 8px 16px; border-radius: 6px; font-size: 13px; font-weight: 500; cursor: pointer; border: none; transition: all 0.2s; text-decoration: none; }
.btn-primary { background: var(--primary); color: var(--white); }
.btn-primary:hover { background: var(--primary-dark); }
.btn-success { background: var(--success); color: var(--white); }
.btn-success:hover { opacity: 0.9; }
.btn-danger { background: var(--danger); color: var(--white); }
.btn-danger:hover { opacity: 0.9; }
.btn-outline { background: transparent; color: var(--gray-700); border: 1px solid var(--gray-300); }
.btn-outline:hover { background: var(--gray-100); }
.btn-sm { padding: 4px 10px; font-size: 12px; }

/* Tables */
.table-wrapper { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; }
th { text-align: left; padding: 10px 12px; font-size: 11px; text-transform: uppercase; letter-spacing: 0.5px; color: var(--gray-500); border-bottom: 2px solid var(--gray-200); font-weight: 600; }
td { padding: 10px 12px; font-size: 13px; border-bottom: 1px solid var(--gray-100); }
tr:hover td { background: var(--gray-50); }

/* Status badges */
.badge { display: inline-block; padding: 2px 8px; border-radius: 12px; font-size: 11px; font-weight: 600; text-transform: uppercase; }
.badge-draft { background: var(--gray-100); color: var(--gray-700); }
.badge-sent { background: #e8f0fe; color: var(--primary); }
.badge-paid { background: #e6f4ea; color: var(--success); }
.badge-overdue { background: #fce8e6; color: var(--danger); }
.badge-cancelled { background: var(--gray-100); color: var(--gray-500); }

/* Forms */
.form-group { margin-bottom: 16px; }
.form-group label { display: block; font-size: 13px; font-weight: 500; margin-bottom: 4px; color: var(--gray-700); }
.form-group input, .form-group select, .form-group textarea { width: 100%; padding: 8px 12px; border: 1px solid var(--gray-300); border-radius: 6px; font-size: 14px; transition: border-color 0.2s; }
.form-group input:focus, .form-group select:focus, .form-group textarea:focus { outline: none; border-color: var(--primary); box-shadow: 0 0 0 3px rgba(26,115,232,0.1); }
.form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.form-row-3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 16px; }

/* Modal */
.modal-overlay { display: none; position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,0.5); z-index: 200; justify-content: center; align-items: flex-start; padding-top: 60px; }
.modal-overlay.active { display: flex; }
.modal { background: var(--white); border-radius: var(--radius); box-shadow: var(--shadow-lg); width: 90%; max-width: 700px; max-height: 80vh; overflow-y: auto; }
.modal-header { display: flex; justify-content: space-between; align-items: center; padding: 16px 20px; border-bottom: 1px solid var(--gray-200); }
.modal-header h3 { font-size: 18px; }
.modal-close { background: none; border: none; font-size: 20px; cursor: pointer; color: var(--gray-500); padding: 4px 8px; }
.modal-body { padding: 20px; }
.modal-footer { padding: 12px 20px; border-top: 1px solid var(--gray-200); display: flex; justify-content: flex-end; gap: 8px; }

/* Items editor */
.items-editor { margin-top: 16px; }
.items-editor table th { font-size: 11px; }
.items-editor input { padding: 6px 8px; font-size: 13px; }
.item-total { font-weight: 600; text-align: right; }
.add-item-btn { margin-top: 8px; }

/* Responsive */
@media (max-width: 768px) {
  .sidebar { transform: translateX(-100%); }
  .sidebar.open { transform: translateX(0); }
  .main { margin-left: 0; padding: 16px; }
  .stats-grid { grid-template-columns: 1fr 1fr; }
  .form-row, .form-row-3 { grid-template-columns: 1fr; }
}

/* Loading */
.loading { text-align: center; padding: 40px; color: var(--gray-500); }
.spinner { display: inline-block; width: 20px; height: 20px; border: 2px solid var(--gray-200); border-top-color: var(--primary); border-radius: 50%; animation: spin 0.6s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }

/* Empty state */
.empty { text-align: center; padding: 40px; color: var(--gray-500); }
.empty p { margin-top: 8px; }

/* Page visibility */
.page { display: none; }
.page.active { display: block; }

/* Chart placeholder */
.chart-bar { display: flex; align-items: flex-end; gap: 8px; height: 150px; padding: 10px 0; }
.chart-bar .bar { flex: 1; background: var(--primary); border-radius: 4px 4px 0 0; min-height: 2px; transition: height 0.3s; position: relative; }
.chart-bar .bar:hover { opacity: 0.8; }
.chart-bar .bar .tooltip { display: none; position: absolute; bottom: 100%; left: 50%; transform: translateX(-50%); background: var(--gray-900); color: white; padding: 4px 8px; border-radius: 4px; font-size: 11px; white-space: nowrap; }
.chart-bar .bar:hover .tooltip { display: block; }
.chart-labels { display: flex; gap: 8px; }
.chart-labels span { flex: 1; text-align: center; font-size: 10px; color: var(--gray-500); }

/* Search */
.search-box { position: relative; }
.search-box input { padding-left: 32px; }
.search-box::before { content: '\1F50D'; position: absolute; left: 10px; top: 50%; transform: translateY(-50%); font-size: 14px; }

/* Notification */
.notification { position: fixed; top: 20px; right: 20px; padding: 12px 20px; border-radius: 6px; color: white; font-size: 14px; z-index: 300; animation: slideIn 0.3s; }
.notification.success { background: var(--success); }
.notification.error { background: var(--danger); }
@keyframes slideIn { from { transform: translateX(100%); opacity: 0; } to { transform: translateX(0); opacity: 1; } }

.hamburger { display: none; background: none; border: none; font-size: 24px; cursor: pointer; padding: 4px 8px; }
@media (max-width: 768px) { .hamburger { display: block; } }
</style>
</head>
<body>
<div class="app">
  <aside class="sidebar" id="sidebar">
    <div class="sidebar-header">
      <h1>InvoiceForge</h1>
      <p>Invoice Management</p>
    </div>
    <nav>
      <a class="active" onclick="showPage('dashboard')"><span class="icon">&#9776;</span> Dashboard</a>
      <a onclick="showPage('invoices')"><span class="icon">&#128196;</span> Invoices</a>
      <a onclick="showPage('clients')"><span class="icon">&#128101;</span> Clients</a>
      <a onclick="showPage('settings')"><span class="icon">&#9881;</span> Settings</a>
      <a onclick="showPage('templates')"><span class="icon">&#127912;</span> Templates</a>
    </nav>
  </aside>

  <main class="main">
    <div class="topbar">
      <div style="display:flex;align-items:center;gap:12px;">
        <button class="hamburger" onclick="document.getElementById('sidebar').classList.toggle('open')">&#9776;</button>
        <h2 id="page-title">Dashboard</h2>
      </div>
      <div class="topbar-actions" id="topbar-actions"></div>
    </div>

    <!-- Dashboard Page -->
    <div class="page active" id="page-dashboard">
      <div class="stats-grid" id="stats-grid">
        <div class="stat-card"><div class="label">Total Revenue</div><div class="value revenue" id="stat-revenue">-</div></div>
        <div class="stat-card"><div class="label">Outstanding</div><div class="value outstanding" id="stat-outstanding">-</div></div>
        <div class="stat-card"><div class="label">Overdue</div><div class="value overdue" id="stat-overdue">-</div></div>
        <div class="stat-card"><div class="label">Clients</div><div class="value info" id="stat-clients">-</div></div>
        <div class="stat-card"><div class="label">Total Invoices</div><div class="value info" id="stat-invoices">-</div></div>
        <div class="stat-card"><div class="label">Paid Invoices</div><div class="value revenue" id="stat-paid">-</div></div>
      </div>
      <div class="card">
        <div class="card-header"><h3>Monthly Revenue</h3></div>
        <div class="chart-bar" id="revenue-chart"></div>
        <div class="chart-labels" id="revenue-labels"></div>
      </div>
      <div class="card">
        <div class="card-header"><h3>Recent Invoices</h3></div>
        <div class="table-wrapper">
          <table><thead><tr><th>Number</th><th>Client</th><th>Amount</th><th>Status</th><th>Date</th></tr></thead>
          <tbody id="recent-invoices"></tbody></table>
        </div>
      </div>
    </div>

    <!-- Invoices Page -->
    <div class="page" id="page-invoices">
      <div class="card">
        <div class="card-header">
          <div style="display:flex;align-items:center;gap:12px;">
            <h3>All Invoices</h3>
            <select id="filter-status" onchange="loadInvoices()" style="padding:4px 8px;border:1px solid var(--gray-300);border-radius:4px;font-size:13px;">
              <option value="">All Status</option>
              <option value="draft">Draft</option>
              <option value="sent">Sent</option>
              <option value="paid">Paid</option>
              <option value="overdue">Overdue</option>
              <option value="cancelled">Cancelled</option>
            </select>
            <label style="display:flex;align-items:center;gap:4px;font-size:13px;color:var(--gray-700);cursor:pointer;margin-left:8px;">
              <input type="checkbox" id="pdf-show-status" style="cursor:pointer;">
              Show status in PDF
            </label>
            <select id="pdf-template-select" style="padding:4px 8px;border:1px solid var(--gray-300);border-radius:4px;font-size:13px;margin-left:8px;">
              <option value="">Default Template</option>
            </select>
          </div>
        </div>
        <div class="table-wrapper">
          <table><thead><tr><th>Number</th><th>Client</th><th>Amount</th><th>Status</th><th>Issue Date</th><th>Due Date</th><th>Actions</th></tr></thead>
          <tbody id="invoices-list"></tbody></table>
        </div>
      </div>
    </div>

    <!-- Clients Page -->
    <div class="page" id="page-clients">
      <div class="card">
        <div class="card-header">
          <div style="display:flex;align-items:center;gap:12px;">
            <h3>Clients</h3>
            <input type="text" id="client-search" placeholder="Search clients..." oninput="loadClients()" style="padding:4px 8px;border:1px solid var(--gray-300);border-radius:4px;font-size:13px;width:200px;">
          </div>
        </div>
        <div class="table-wrapper">
          <table><thead><tr><th>Name</th><th>Email</th><th>City</th><th>Country</th><th>Tax ID</th><th>Actions</th></tr></thead>
          <tbody id="clients-list"></tbody></table>
        </div>
      </div>
    </div>

    <!-- Settings Page -->
    <div class="page" id="page-settings">
      <div class="card">
        <div class="card-header"><h3>Organization Settings</h3></div>
        <form id="org-form" onsubmit="saveOrganization(event)">
          <div class="form-row">
            <div class="form-group"><label>Company Name</label><input type="text" id="org-name" required></div>
            <div class="form-group"><label>Email</label><input type="email" id="org-email"></div>
          </div>
          <div class="form-row">
            <div class="form-group"><label>Phone</label><input type="text" id="org-phone"></div>
            <div class="form-group"><label>Tax ID</label><input type="text" id="org-tax-id"></div>
          </div>
          <div class="form-group"><label>Address</label><input type="text" id="org-address"></div>
          <div class="form-row">
            <div class="form-group"><label>City</label><input type="text" id="org-city"></div>
            <div class="form-group"><label>Country</label><input type="text" id="org-country"></div>
          </div>
          <div class="form-group"><label>Payment Information</label><textarea id="org-payment-info" rows="4" placeholder="Bank account details or payment instructions..."></textarea></div>
          <button type="submit" class="btn btn-primary">Save Settings</button>
        </form>
      </div>
    </div>

    <!-- Templates Page -->
    <div class="page" id="page-templates">
      <div class="card">
        <div class="card-header">
          <h3>Invoice Templates</h3>
        </div>
        <div id="templates-grid" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:20px;padding:8px 0;"></div>
      </div>
    </div>
  </main>
</div>

<!-- Invoice Modal -->
<div class="modal-overlay" id="invoice-modal">
  <div class="modal">
    <div class="modal-header">
      <h3 id="invoice-modal-title">Create Invoice</h3>
      <button class="modal-close" onclick="closeModal('invoice-modal')">&times;</button>
    </div>
    <div class="modal-body">
      <form id="invoice-form" onsubmit="saveInvoice(event)">
        <input type="hidden" id="inv-id">
        <div class="form-row">
          <div class="form-group"><label>Client *</label>
            <select id="inv-client" required><option value="">Select client...</option></select>
          </div>
          <div class="form-group"><label>Currency</label>
            <select id="inv-currency"></select>
          </div>
        </div>
        <div class="form-row">
          <div class="form-group"><label>Issue Date *</label><input type="date" id="inv-issue-date" required></div>
          <div class="form-group"><label>Due Date *</label><input type="date" id="inv-due-date" required></div>
        </div>
        <div class="form-group"><label>Template</label>
          <select id="inv-template"><option value="">Default</option></select>
        </div>
        <div class="form-group"><label>Notes</label><textarea id="inv-notes" rows="2"></textarea></div>
        <h4 style="margin:16px 0 8px;">Items</h4>
        <div class="items-editor">
          <table>
            <thead><tr><th>Description</th><th>Qty</th><th>Unit Price</th><th>Tax %</th><th>Discount</th><th>Total</th><th></th></tr></thead>
            <tbody id="invoice-items"></tbody>
          </table>
          <button type="button" class="btn btn-outline btn-sm add-item-btn" onclick="addInvoiceItem()">+ Add Item</button>
        </div>
        <div style="text-align:right;margin-top:16px;">
          <div>Subtotal: <strong id="inv-subtotal">0.00</strong></div>
          <div>Tax: <strong id="inv-tax">0.00</strong></div>
          <div style="font-size:18px;margin-top:8px;">Total: <strong id="inv-total" style="color:var(--primary);">0.00</strong></div>
        </div>
      </form>
    </div>
    <div class="modal-footer">
      <button class="btn btn-outline" onclick="closeModal('invoice-modal')">Cancel</button>
      <button class="btn btn-primary" onclick="document.getElementById('invoice-form').requestSubmit()">Save Invoice</button>
    </div>
  </div>
</div>

<!-- Client Modal -->
<div class="modal-overlay" id="client-modal">
  <div class="modal">
    <div class="modal-header">
      <h3 id="client-modal-title">Add Client</h3>
      <button class="modal-close" onclick="closeModal('client-modal')">&times;</button>
    </div>
    <div class="modal-body">
      <form id="client-form" onsubmit="saveClient(event)">
        <input type="hidden" id="cli-id">
        <div class="form-group"><label>Name *</label><input type="text" id="cli-name" required></div>
        <div class="form-row">
          <div class="form-group"><label>Email</label><input type="email" id="cli-email"></div>
          <div class="form-group"><label>Phone</label><input type="text" id="cli-phone"></div>
        </div>
        <div class="form-group"><label>Address</label><input type="text" id="cli-address"></div>
        <div class="form-row">
          <div class="form-group"><label>City</label><input type="text" id="cli-city"></div>
          <div class="form-group"><label>Country</label><input type="text" id="cli-country"></div>
        </div>
        <div class="form-group"><label>Tax ID</label><input type="text" id="cli-tax-id"></div>
      </form>
    </div>
    <div class="modal-footer">
      <button class="btn btn-outline" onclick="closeModal('client-modal')">Cancel</button>
      <button class="btn btn-primary" onclick="document.getElementById('client-form').requestSubmit()">Save Client</button>
    </div>
  </div>
</div>

<!-- Payment Modal -->
<div class="modal-overlay" id="payment-modal">
  <div class="modal" style="max-width:400px;">
    <div class="modal-header">
      <h3>Record Payment</h3>
      <button class="modal-close" onclick="closeModal('payment-modal')">&times;</button>
    </div>
    <div class="modal-body">
      <form id="payment-form" onsubmit="submitPayment(event)">
        <input type="hidden" id="pay-inv-id">
        <div class="form-group"><label>Amount *</label><input type="number" step="0.01" id="pay-amount" required></div>
        <div class="form-group"><label>Method</label>
          <select id="pay-method">
            <option value="bank_transfer">Bank Transfer</option>
            <option value="credit_card">Credit Card</option>
            <option value="paypal">PayPal</option>
            <option value="cash">Cash</option>
            <option value="other">Other</option>
          </select>
        </div>
        <div class="form-group"><label>Reference</label><input type="text" id="pay-reference"></div>
      </form>
    </div>
    <div class="modal-footer">
      <button class="btn btn-outline" onclick="closeModal('payment-modal')">Cancel</button>
      <button class="btn btn-success" onclick="document.getElementById('payment-form').requestSubmit()">Record Payment</button>
    </div>
  </div>
</div>

<!-- Template Modal -->
<div class="modal-overlay" id="template-modal">
  <div class="modal" style="max-width:550px;">
    <div class="modal-header">
      <h3 id="template-modal-title">Create Template</h3>
      <button class="modal-close" onclick="closeModal('template-modal')">&times;</button>
    </div>
    <div class="modal-body">
      <form id="template-form" onsubmit="saveTemplate(event)">
        <input type="hidden" id="tmpl-id">
        <div class="form-group"><label>Template Name *</label><input type="text" id="tmpl-name" required></div>
        <div class="form-row">
          <div class="form-group"><label>Primary Color</label><input type="color" id="tmpl-primary" value="#1a73e8" style="height:36px;padding:2px;"></div>
          <div class="form-group"><label>Secondary Color (Table BG)</label><input type="color" id="tmpl-secondary" value="#f8f9fa" style="height:36px;padding:2px;"></div>
        </div>
        <div class="form-group"><label>Footer Text</label><input type="text" id="tmpl-footer" placeholder="Thank you for your business!"></div>
        <div style="display:flex;flex-wrap:wrap;gap:16px;margin-top:12px;">
          <label style="display:flex;align-items:center;gap:6px;font-size:13px;cursor:pointer;">
            <input type="checkbox" id="tmpl-show-tax-id" checked> Show Tax ID
          </label>
          <label style="display:flex;align-items:center;gap:6px;font-size:13px;cursor:pointer;">
            <input type="checkbox" id="tmpl-show-payment-info" checked> Show Payment Info
          </label>
          <label style="display:flex;align-items:center;gap:6px;font-size:13px;cursor:pointer;">
            <input type="checkbox" id="tmpl-show-status"> Show Status
          </label>
        </div>
      </form>
    </div>
    <div class="modal-footer">
      <button class="btn btn-outline" onclick="closeModal('template-modal')">Cancel</button>
      <button class="btn btn-primary" onclick="document.getElementById('template-form').requestSubmit()">Save Template</button>
    </div>
  </div>
</div>

<script src="/app.js"></script>
</body>
</html>"""

# JavaScript for the dashboard
DASHBOARD_JS = r"""
// ==================== State ====================
let currentPage = 'dashboard';
let allClients = [];
let currencies = {};

// ==================== API Helper ====================
async function api(path, options = {}) {
  const opts = {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  };
  if (options.body && typeof options.body === 'object') {
    opts.body = JSON.stringify(options.body);
  }
  const resp = await fetch('/api/' + path, opts);
  const data = await resp.json();
  if (!resp.ok) throw new Error(data.error || 'Request failed');
  return data;
}

// ==================== Notifications ====================
function notify(msg, type = 'success') {
  const el = document.createElement('div');
  el.className = 'notification ' + type;
  el.textContent = msg;
  document.body.appendChild(el);
  setTimeout(() => el.remove(), 3000);
}

// ==================== Navigation ====================
function showPage(page) {
  currentPage = page;
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.getElementById('page-' + page).classList.add('active');
  document.querySelectorAll('.sidebar nav a').forEach(a => a.classList.remove('active'));
  const links = document.querySelectorAll('.sidebar nav a');
  const idx = { dashboard: 0, invoices: 1, clients: 2, settings: 3, templates: 4 }[page];
  if (links[idx]) links[idx].classList.add('active');

  const titles = { dashboard: 'Dashboard', invoices: 'Invoices', clients: 'Clients', settings: 'Settings', templates: 'Templates' };
  document.getElementById('page-title').textContent = titles[page] || page;

  const actions = document.getElementById('topbar-actions');
  actions.innerHTML = '';
  if (page === 'invoices') {
    actions.innerHTML = '<button class="btn btn-primary" onclick="openInvoiceModal()">+ New Invoice</button>';
  } else if (page === 'clients') {
    actions.innerHTML = '<button class="btn btn-primary" onclick="openClientModal()">+ New Client</button>';
  } else if (page === 'templates') {
    actions.innerHTML = '<button class="btn btn-primary" onclick="openTemplateModal()">+ New Template</button>';
  }

  document.getElementById('sidebar').classList.remove('open');

  // Load data
  if (page === 'dashboard') loadDashboard();
  else if (page === 'invoices') loadInvoices();
  else if (page === 'clients') loadClients();
  else if (page === 'settings') loadSettings();
  else if (page === 'templates') loadTemplates();
}

// ==================== Modal ====================
function openModal(id) { document.getElementById(id).classList.add('active'); }
function closeModal(id) { document.getElementById(id).classList.remove('active'); }

// ==================== Format ====================
function fmt(n) { return Number(n).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
function statusBadge(s) { return '<span class="badge badge-' + s + '">' + s + '</span>'; }

// ==================== Dashboard ====================
async function loadDashboard() {
  try {
    const stats = await api('stats/overview');
    document.getElementById('stat-revenue').textContent = fmt(stats.total_revenue);
    document.getElementById('stat-outstanding').textContent = fmt(stats.outstanding);
    document.getElementById('stat-overdue').textContent = fmt(stats.overdue);
    document.getElementById('stat-clients').textContent = stats.total_clients;
    document.getElementById('stat-invoices').textContent = stats.total_invoices;
    document.getElementById('stat-paid').textContent = stats.paid_invoices;

    // Revenue chart
    const chart = document.getElementById('revenue-chart');
    const labels = document.getElementById('revenue-labels');
    const monthly = stats.monthly_revenue || [];
    const maxRev = Math.max(...monthly.map(m => m.revenue), 1);
    chart.innerHTML = monthly.map(m => {
      const h = Math.max((m.revenue / maxRev) * 130, 2);
      return '<div class="bar" style="height:' + h + 'px"><div class="tooltip">' + fmt(m.revenue) + '</div></div>';
    }).join('');
    labels.innerHTML = monthly.map(m => '<span>' + m.month_name.substring(0, 3) + '</span>').join('');

    // Recent invoices
    const invoices = await api('invoices');
    const tbody = document.getElementById('recent-invoices');
    const recent = invoices.slice(0, 5);
    if (recent.length === 0) {
      tbody.innerHTML = '<tr><td colspan="5" style="text-align:center;color:#9aa0a6;">No invoices yet</td></tr>';
    } else {
      tbody.innerHTML = recent.map(inv =>
        '<tr><td><a href="#" onclick="viewInvoice(' + inv.id + ');return false;">' + esc(inv.invoice_number) + '</a></td>' +
        '<td>' + esc(inv.client_name || '') + '</td>' +
        '<td>' + fmt(inv.total) + '</td>' +
        '<td>' + statusBadge(inv.status) + '</td>' +
        '<td>' + esc(inv.issue_date) + '</td></tr>'
      ).join('');
    }
  } catch (e) {
    console.error('Dashboard error:', e);
  }
}

// ==================== Invoices ====================
async function loadInvoices() {
  try {
    // Populate template selector
    const tmplSelect = document.getElementById('pdf-template-select');
    if (tmplSelect && tmplSelect.options.length <= 1) {
      const tmpls = await api('templates');
      tmplSelect.innerHTML = '<option value="">Default Template</option>' +
        tmpls.map(t => '<option value="' + t.id + '">' + esc(t.name) + '</option>').join('');
    }

    const status = document.getElementById('filter-status').value;
    const query = status ? 'invoices?status=' + status : 'invoices';
    const invoices = await api(query);
    const tbody = document.getElementById('invoices-list');
    if (invoices.length === 0) {
      tbody.innerHTML = '<tr><td colspan="7" class="empty">No invoices found</td></tr>';
      return;
    }
    tbody.innerHTML = invoices.map(inv =>
      '<tr><td>' + esc(inv.invoice_number) + '</td>' +
      '<td>' + esc(inv.client_name || '') + '</td>' +
      '<td>' + fmt(inv.total) + '</td>' +
      '<td>' + statusBadge(inv.status) + '</td>' +
      '<td>' + esc(inv.issue_date) + '</td>' +
      '<td>' + esc(inv.due_date) + '</td>' +
      '<td>' +
        '<button class="btn btn-sm btn-outline" onclick="viewInvoice(' + inv.id + ')">View</button> ' +
        (inv.status === 'draft' || inv.status === 'sent' ?
          '<button class="btn btn-sm btn-success" onclick="openPaymentModal(' + inv.id + ',' + inv.total + ')">Pay</button> ' : '') +
        '<button class="btn btn-sm btn-outline" onclick="downloadPdf(' + inv.id + ')">PDF</button> ' +
        '<button class="btn btn-sm btn-danger" onclick="deleteInvoice(' + inv.id + ')">Delete</button>' +
      '</td></tr>'
    ).join('');
  } catch (e) {
    console.error('Load invoices error:', e);
    notify('Failed to load invoices', 'error');
  }
}

async function openInvoiceModal(editId) {
  // Load clients for dropdown
  allClients = await api('clients');
  const sel = document.getElementById('inv-client');
  sel.innerHTML = '<option value="">Select client...</option>' +
    allClients.map(c => '<option value="' + c.id + '">' + esc(c.name) + '</option>').join('');

  // Load currencies
  if (Object.keys(currencies).length === 0) {
    currencies = await api('currencies');
  }
  const curSel = document.getElementById('inv-currency');
  curSel.innerHTML = Object.keys(currencies).map(code =>
    '<option value="' + code + '">' + code + ' - ' + currencies[code].name + '</option>'
  ).join('');

  // Load templates
  const allTemplates = await api('templates');
  const tmplSel = document.getElementById('inv-template');
  tmplSel.innerHTML = '<option value="">Default</option>' +
    allTemplates.map(t => '<option value="' + t.id + '">' + esc(t.name) + '</option>').join('');

  const title = document.getElementById('invoice-modal-title');
  document.getElementById('inv-id').value = '';
  document.getElementById('inv-client').value = '';
  document.getElementById('inv-currency').value = 'USD';
  document.getElementById('inv-template').value = '';
  document.getElementById('inv-issue-date').value = new Date().toISOString().split('T')[0];
  // Default due date: last day of current month
  const now = new Date();
  const lastDay = new Date(now.getFullYear(), now.getMonth() + 1, 0);
  document.getElementById('inv-due-date').value = lastDay.toISOString().split('T')[0];
  document.getElementById('inv-notes').value = '';
  document.getElementById('invoice-items').innerHTML = '';

  if (editId) {
    title.textContent = 'Edit Invoice';
    const inv = await api('invoices/' + editId);
    document.getElementById('inv-id').value = inv.id;
    document.getElementById('inv-client').value = inv.client_id;
    document.getElementById('inv-currency').value = inv.currency;
    document.getElementById('inv-issue-date').value = inv.issue_date;
    document.getElementById('inv-due-date').value = inv.due_date;
    document.getElementById('inv-notes').value = inv.notes || '';
    if (inv.items) {
      inv.items.forEach(item => addInvoiceItem(item));
    }
  } else {
    title.textContent = 'Create Invoice';
    addInvoiceItem();
  }
  recalcInvoice();
  openModal('invoice-modal');
}

function addInvoiceItem(data) {
  const tbody = document.getElementById('invoice-items');
  const tr = document.createElement('tr');
  tr.innerHTML =
    '<td><input type="text" class="item-desc" value="' + esc(data ? data.description : '') + '" required style="width:100%"></td>' +
    '<td><input type="number" class="item-qty" value="' + (data ? data.quantity : 1) + '" min="0" step="any" style="width:60px" oninput="recalcInvoice()"></td>' +
    '<td><input type="number" class="item-price" value="' + (data ? data.unit_price : 0) + '" min="0" step="0.01" style="width:80px" oninput="recalcInvoice()"></td>' +
    '<td><input type="number" class="item-tax" value="' + (data ? data.tax_rate : 0) + '" min="0" step="any" style="width:60px" oninput="recalcInvoice()"></td>' +
    '<td><input type="number" class="item-disc" value="' + (data ? data.discount : 0) + '" min="0" step="0.01" style="width:70px" oninput="recalcInvoice()"></td>' +
    '<td class="item-total">0.00</td>' +
    '<td><button type="button" class="btn btn-sm btn-danger" onclick="this.closest(\'tr\').remove();recalcInvoice()">X</button></td>';
  tbody.appendChild(tr);
  recalcInvoice();
}

function recalcInvoice() {
  let subtotal = 0, tax = 0;
  document.querySelectorAll('#invoice-items tr').forEach(tr => {
    const qty = parseFloat(tr.querySelector('.item-qty').value) || 0;
    const price = parseFloat(tr.querySelector('.item-price').value) || 0;
    const taxRate = parseFloat(tr.querySelector('.item-tax').value) || 0;
    const disc = parseFloat(tr.querySelector('.item-disc').value) || 0;
    const base = qty * price - disc;
    const taxAmt = base * taxRate / 100;
    const total = base + taxAmt;
    subtotal += base;
    tax += taxAmt;
    tr.querySelector('.item-total').textContent = fmt(total);
  });
  document.getElementById('inv-subtotal').textContent = fmt(subtotal);
  document.getElementById('inv-tax').textContent = fmt(tax);
  document.getElementById('inv-total').textContent = fmt(subtotal + tax);
}

async function saveInvoice(e) {
  e.preventDefault();
  const id = document.getElementById('inv-id').value;
  const items = [];
  document.querySelectorAll('#invoice-items tr').forEach(tr => {
    items.push({
      description: tr.querySelector('.item-desc').value,
      quantity: parseFloat(tr.querySelector('.item-qty').value) || 0,
      unit_price: parseFloat(tr.querySelector('.item-price').value) || 0,
      tax_rate: parseFloat(tr.querySelector('.item-tax').value) || 0,
      discount: parseFloat(tr.querySelector('.item-disc').value) || 0,
    });
  });

  const data = {
    client_id: parseInt(document.getElementById('inv-client').value),
    currency: document.getElementById('inv-currency').value,
    issue_date: document.getElementById('inv-issue-date').value,
    due_date: document.getElementById('inv-due-date').value,
    notes: document.getElementById('inv-notes').value,
    items: items,
  };

  try {
    if (id) {
      await api('invoices/' + id, { method: 'PUT', body: data });
      notify('Invoice updated');
    } else {
      await api('invoices', { method: 'POST', body: data });
      notify('Invoice created');
    }
    closeModal('invoice-modal');
    loadInvoices();
  } catch (e) {
    notify(e.message, 'error');
  }
}

async function viewInvoice(id) {
  await openInvoiceModal(id);
}

async function deleteInvoice(id) {
  if (!confirm('Delete this invoice?')) return;
  try {
    await api('invoices/' + id, { method: 'DELETE' });
    notify('Invoice deleted');
    loadInvoices();
  } catch (e) {
    notify(e.message, 'error');
  }
}

function downloadPdf(id) {
  const showStatus = document.getElementById('pdf-show-status') && document.getElementById('pdf-show-status').checked;
  const templateSel = document.getElementById('pdf-template-select');
  const templateId = templateSel ? templateSel.value : '';
  let url = '/api/invoices/' + id + '/pdf';
  const params = [];
  if (showStatus) params.push('show_status=1');
  if (templateId) params.push('template_id=' + templateId);
  if (params.length) url += '?' + params.join('&');
  window.open(url, '_blank');
}

// ==================== Payments ====================
function openPaymentModal(invId, total) {
  document.getElementById('pay-inv-id').value = invId;
  document.getElementById('pay-amount').value = total;
  document.getElementById('pay-amount').max = total;
  document.getElementById('pay-reference').value = '';
  openModal('payment-modal');
}

async function submitPayment(e) {
  e.preventDefault();
  const invId = document.getElementById('pay-inv-id').value;
  try {
    await api('invoices/' + invId + '/pay', {
      method: 'POST',
      body: {
        amount: parseFloat(document.getElementById('pay-amount').value),
        method: document.getElementById('pay-method').value,
        reference: document.getElementById('pay-reference').value,
      }
    });
    notify('Payment recorded');
    closeModal('payment-modal');
    loadInvoices();
  } catch (e) {
    notify(e.message, 'error');
  }
}

// ==================== Clients ====================
async function loadClients() {
  try {
    const search = document.getElementById('client-search').value;
    const query = search ? 'clients?search=' + encodeURIComponent(search) : 'clients';
    const clients = await api(query);
    const tbody = document.getElementById('clients-list');
    if (clients.length === 0) {
      tbody.innerHTML = '<tr><td colspan="6" class="empty">No clients found</td></tr>';
      return;
    }
    tbody.innerHTML = clients.map(c =>
      '<tr><td>' + esc(c.name) + '</td>' +
      '<td>' + esc(c.email) + '</td>' +
      '<td>' + esc(c.city) + '</td>' +
      '<td>' + esc(c.country) + '</td>' +
      '<td>' + esc(c.tax_id) + '</td>' +
      '<td>' +
        '<button class="btn btn-sm btn-outline" onclick="editClient(' + c.id + ')">Edit</button> ' +
        '<button class="btn btn-sm btn-danger" onclick="deleteClient(' + c.id + ')">Delete</button>' +
      '</td></tr>'
    ).join('');
  } catch (e) {
    console.error('Load clients error:', e);
    notify('Failed to load clients', 'error');
  }
}

function openClientModal() {
  document.getElementById('client-modal-title').textContent = 'Add Client';
  document.getElementById('cli-id').value = '';
  document.getElementById('cli-name').value = '';
  document.getElementById('cli-email').value = '';
  document.getElementById('cli-phone').value = '';
  document.getElementById('cli-address').value = '';
  document.getElementById('cli-city').value = '';
  document.getElementById('cli-country').value = '';
  document.getElementById('cli-tax-id').value = '';
  openModal('client-modal');
}

async function editClient(id) {
  try {
    const c = await api('clients/' + id);
    document.getElementById('client-modal-title').textContent = 'Edit Client';
    document.getElementById('cli-id').value = c.id;
    document.getElementById('cli-name').value = c.name;
    document.getElementById('cli-email').value = c.email;
    document.getElementById('cli-phone').value = c.phone;
    document.getElementById('cli-address').value = c.address;
    document.getElementById('cli-city').value = c.city;
    document.getElementById('cli-country').value = c.country;
    document.getElementById('cli-tax-id').value = c.tax_id;
    openModal('client-modal');
  } catch (e) {
    notify(e.message, 'error');
  }
}

async function saveClient(e) {
  e.preventDefault();
  const id = document.getElementById('cli-id').value;
  const data = {
    name: document.getElementById('cli-name').value,
    email: document.getElementById('cli-email').value,
    phone: document.getElementById('cli-phone').value,
    address: document.getElementById('cli-address').value,
    city: document.getElementById('cli-city').value,
    country: document.getElementById('cli-country').value,
    tax_id: document.getElementById('cli-tax-id').value,
  };
  try {
    if (id) {
      await api('clients/' + id, { method: 'PUT', body: data });
      notify('Client updated');
    } else {
      await api('clients', { method: 'POST', body: data });
      notify('Client created');
    }
    closeModal('client-modal');
    loadClients();
  } catch (e) {
    notify(e.message, 'error');
  }
}

async function deleteClient(id) {
  if (!confirm('Delete this client?')) return;
  try {
    await api('clients/' + id, { method: 'DELETE' });
    notify('Client deleted');
    loadClients();
  } catch (e) {
    notify(e.message, 'error');
  }
}

// ==================== Settings ====================
async function loadSettings() {
  try {
    const org = await api('organization');
    document.getElementById('org-name').value = org.name || '';
    document.getElementById('org-email').value = org.email || '';
    document.getElementById('org-phone').value = org.phone || '';
    document.getElementById('org-tax-id').value = org.tax_id || '';
    document.getElementById('org-address').value = org.address || '';
    document.getElementById('org-city').value = org.city || '';
    document.getElementById('org-country').value = org.country || '';
    document.getElementById('org-payment-info').value = org.payment_info || '';
  } catch (e) {
    console.error('Settings error:', e);
  }
}

async function saveOrganization(e) {
  e.preventDefault();
  try {
    await api('organization', {
      method: 'PUT',
      body: {
        name: document.getElementById('org-name').value,
        email: document.getElementById('org-email').value,
        phone: document.getElementById('org-phone').value,
        tax_id: document.getElementById('org-tax-id').value,
        address: document.getElementById('org-address').value,
        city: document.getElementById('org-city').value,
        country: document.getElementById('org-country').value,
        payment_info: document.getElementById('org-payment-info').value,
      }
    });
    notify('Settings saved');
  } catch (e) {
    notify(e.message, 'error');
  }
}

// ==================== Utility ====================
function esc(s) {
  if (!s) return '';
  const d = document.createElement('div');
  d.textContent = s;
  return d.innerHTML;
}

// ==================== Templates ====================
async function loadTemplates() {
  try {
    const templates = await api('templates');
    const grid = document.getElementById('templates-grid');
    if (templates.length === 0) {
      grid.innerHTML = '<div class="empty" style="grid-column:1/-1;"><p>No templates yet. Create one to get started.</p></div>';
      return;
    }
    grid.innerHTML = templates.map(t =>
      '<div style="border:1px solid var(--gray-200);border-radius:8px;overflow:hidden;background:white;box-shadow:var(--shadow);">' +
        '<div style="height:200px;border-bottom:1px solid var(--gray-200);background:var(--gray-50);overflow:hidden;">' +
          '<iframe src="/api/templates/' + t.id + '/preview" style="width:200%;height:200%;transform:scale(0.5);transform-origin:top left;border:none;pointer-events:none;"></iframe>' +
        '</div>' +
        '<div style="padding:12px;">' +
          '<div style="display:flex;align-items:center;gap:8px;margin-bottom:8px;">' +
            '<span style="display:inline-block;width:14px;height:14px;border-radius:50%;background:' + esc(t.primary_color) + ';"></span>' +
            '<strong style="font-size:14px;">' + esc(t.name) + '</strong>' +
          '</div>' +
          '<div style="font-size:11px;color:var(--gray-500);margin-bottom:10px;">' +
            (t.show_tax_id ? 'Tax ID ' : '') +
            (t.show_payment_info ? '&middot; Payment Info ' : '') +
            (t.show_status ? '&middot; Status' : '') +
          '</div>' +
          '<div style="display:flex;gap:6px;">' +
            '<button class="btn btn-sm btn-outline" onclick="editTemplate(' + t.id + ')">Edit</button>' +
            '<button class="btn btn-sm btn-outline" onclick="window.open(\'/api/templates/' + t.id + '/preview\',\'_blank\')">Preview</button>' +
            '<button class="btn btn-sm btn-danger" onclick="deleteTemplate(' + t.id + ')">Delete</button>' +
          '</div>' +
        '</div>' +
      '</div>'
    ).join('');
  } catch (e) {
    console.error('Load templates error:', e);
    notify('Failed to load templates', 'error');
  }
}

function openTemplateModal(editData) {
  document.getElementById('template-modal-title').textContent = editData ? 'Edit Template' : 'Create Template';
  document.getElementById('tmpl-id').value = editData ? editData.id : '';
  document.getElementById('tmpl-name').value = editData ? editData.name : '';
  document.getElementById('tmpl-primary').value = editData ? editData.primary_color : '#1a73e8';
  document.getElementById('tmpl-secondary').value = editData ? editData.secondary_color : '#f8f9fa';
  document.getElementById('tmpl-footer').value = editData ? (editData.footer_text || '') : 'Thank you for your business!';
  document.getElementById('tmpl-show-tax-id').checked = editData ? editData.show_tax_id : true;
  document.getElementById('tmpl-show-payment-info').checked = editData ? editData.show_payment_info : true;
  document.getElementById('tmpl-show-status').checked = editData ? editData.show_status : false;
  openModal('template-modal');
}

async function editTemplate(id) {
  try {
    const t = await api('templates/' + id);
    openTemplateModal(t);
  } catch (e) {
    notify(e.message, 'error');
  }
}

async function saveTemplate(e) {
  e.preventDefault();
  const id = document.getElementById('tmpl-id').value;
  const data = {
    name: document.getElementById('tmpl-name').value,
    primary_color: document.getElementById('tmpl-primary').value,
    secondary_color: document.getElementById('tmpl-secondary').value,
    footer_text: document.getElementById('tmpl-footer').value,
    show_tax_id: document.getElementById('tmpl-show-tax-id').checked,
    show_payment_info: document.getElementById('tmpl-show-payment-info').checked,
    show_status: document.getElementById('tmpl-show-status').checked,
  };
  try {
    if (id) {
      await api('templates/' + id, { method: 'PUT', body: data });
      notify('Template updated');
    } else {
      await api('templates', { method: 'POST', body: data });
      notify('Template created');
    }
    closeModal('template-modal');
    loadTemplates();
  } catch (e) {
    notify(e.message, 'error');
  }
}

async function deleteTemplate(id) {
  if (!confirm('Delete this template?')) return;
  try {
    await api('templates/' + id, { method: 'DELETE' });
    notify('Template deleted');
    loadTemplates();
  } catch (e) {
    notify(e.message, 'error');
  }
}

// ==================== Init ====================
document.addEventListener('DOMContentLoaded', () => {
  loadDashboard();
});
"""
