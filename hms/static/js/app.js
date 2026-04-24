/* app.js — MediCore HMS Frontend Logic */

const COLORS = ['#00d4aa','#0ea5e9','#a78bfa','#f472b6','#f59e0b','#22c55e','#ef4444','#fb923c'];

// ── NAVIGATION ───────────────────────────────────────────
const PAGE_TITLES = {
  dashboard:'Dashboard', patients:'Patient Registry', appointments:'Appointments',
  doctors:'Medical Staff', wards:'Wards & Beds', pharmacy:'Pharmacy',
  billing:'Billing', lab:'Laboratory'
};

const VIEW_MODALS = {
  patients:'patientModal', appointments:'apptModal', doctors:'doctorModal',
  pharmacy:'pharmaModal', billing:'billModal', lab:'labModal', dashboard:'patientModal'
};

let currentView = 'dashboard';

document.querySelectorAll('.nav-item').forEach(el => {
  el.addEventListener('click', () => {
    const view = el.dataset.view;
    document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    document.getElementById('view-' + view).classList.add('active');
    el.classList.add('active');
    document.getElementById('pageTitle').textContent = PAGE_TITLES[view] || view;
    currentView = view;
    loadView(view);
  });
});

document.getElementById('addBtn').addEventListener('click', () => {
  const modal = VIEW_MODALS[currentView];
  if (modal) openModal(modal);
});

function loadView(view) {
  const loaders = {
    dashboard:    loadDashboard,
    patients:     loadPatients,
    appointments: loadAppointments,
    doctors:      loadDoctors,
    wards:        loadWards,
    pharmacy:     loadPharmacy,
    billing:      loadBilling,
    lab:          loadLab,
  };
  if (loaders[view]) loaders[view]();
}

// ── API HELPER ────────────────────────────────────────────
async function api(url, method='GET', body=null) {
  const opts = { method, headers: {'Content-Type':'application/json'} };
  if (body) opts.body = JSON.stringify(body);
  const res = await fetch(url, opts);
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

// ── HELPERS ───────────────────────────────────────────────
function statusBadge(s) {
  const map = {
    'Admitted':'badge-blue','Outpatient':'badge-teal','Discharged':'badge-purple',
    'Critical':'badge-red','Scheduled':'badge-green','Completed':'badge-teal',
    'Pending':'badge-amber','Cancelled':'badge-red','Available':'badge-green',
    'On Leave':'badge-amber','Off-Duty':'badge-red','Processing':'badge-blue',
    'Paid':'badge-green','Overdue':'badge-red','Routine':'badge-teal',
    'Urgent':'badge-amber','STAT':'badge-red'
  };
  return map[s] || 'badge-blue';
}

function colorFor(id) { return COLORS[id % COLORS.length]; }

function initials(name) {
  const parts = name.split(' ');
  return (parts[0]?.[0] || '') + (parts[parts.length-1]?.[0] || '');
}

function rupee(n) { return '₹' + Number(n).toLocaleString('en-IN'); }

function toast(msg, type='success') {
  const c = document.getElementById('toastCt');
  const t = document.createElement('div');
  t.className = `toast ${type}`;
  t.innerHTML = `<span>${type==='success'?'✅':'❌'}</span>${msg}`;
  c.appendChild(t);
  setTimeout(() => t.remove(), 3500);
}

// ── MODAL ─────────────────────────────────────────────────
async function openModal(id) {
  await populateSelects();
  document.getElementById(id).classList.add('open');
}

function closeModal(id) {
  document.getElementById(id).classList.remove('open');
}

document.querySelectorAll('.modal-backdrop').forEach(m => {
  m.addEventListener('click', e => { if (e.target === m) m.classList.remove('open'); });
});

async function populateSelects() {
  try {
    const [patients, doctors] = await Promise.all([
      api('/api/patients'), api('/api/doctors')
    ]);
    const ptOpts = patients.map(p => `<option value="${p.full_name}">${p.full_name}</option>`).join('');
    const drOpts = doctors.map(d => `<option value="${d.full_name}">${d.full_name}</option>`).join('');
    const drNames = doctors.map(d => `<option value="${d.full_name}">${d.full_name}</option>`).join('');
    ['af-patient','bf-patient','lf-patient'].forEach(id => {
      const el = document.getElementById(id);
      if (el) el.innerHTML = ptOpts;
    });
    ['af-doctor','lf-doctor','pf-doctor'].forEach(id => {
      const el = document.getElementById(id);
      if (el) el.innerHTML = drNames;
    });
  } catch(e) { console.warn('Could not populate selects:', e); }
}

// ── DASHBOARD ────────────────────────────────────────────
async function loadDashboard() {
  try {
    const d = await api('/api/dashboard');
    document.getElementById('s-patients').textContent = d.stats.total_patients;
    document.getElementById('s-doctors').textContent  = d.stats.total_doctors;
    document.getElementById('s-appts').textContent    = d.stats.today_appointments;
    document.getElementById('s-critical').textContent = d.stats.critical;

    document.getElementById('dash-timeline').innerHTML = d.today_schedule.map(a => `
      <div class="timeline-item">
        <div class="timeline-time">${a.time}</div>
        <div class="timeline-dot"></div>
        <div class="timeline-content">
          <div class="timeline-name">${a.patient_name}</div>
          <div class="timeline-detail">${a.doctor_name} · ${a.appt_type} · <span class="badge ${statusBadge(a.status)}">${a.status}</span></div>
        </div>
      </div>`).join('') || '<div style="color:var(--text-muted);font-size:13px">No appointments today</div>';

    document.getElementById('dash-patients').innerHTML = d.recent_patients.map(p => `
      <tr>
        <td><div class="td-flex">
          <div class="mini-avatar" style="background:${colorFor(p.id)}">${initials(p.full_name)}</div>
          <div><div class="td-name">${p.full_name}</div><div style="font-size:11px;color:var(--text-dim)">${p.patient_id}</div></div>
        </div></td>
        <td>${p.condition}</td>
        <td><span class="badge ${statusBadge(p.status)}">${p.status}</span></td>
      </tr>`).join('');

    document.getElementById('dash-stock').innerHTML = d.low_stock.map(m => `
      <tr>
        <td class="td-name">${m.name}</td>
        <td>${m.stock} units</td>
        <td><span class="badge ${m.stock_status==='Critical'?'badge-red':'badge-amber'}">${m.stock_status}</span></td>
      </tr>`).join('') || '<tr><td colspan="3" style="text-align:center;color:var(--text-muted)">All stock levels OK ✓</td></tr>';

    document.getElementById('dash-revenue').textContent = rupee(d.revenue.total_paid);
    document.getElementById('dash-pending').textContent = rupee(d.revenue.pending);
  } catch(e) { console.error('Dashboard load error:', e); }
}

// ── PATIENTS ─────────────────────────────────────────────
async function loadPatients() {
  const q  = document.getElementById('pt-search')?.value || '';
  const st = document.getElementById('pt-status')?.value || '';
  const dp = document.getElementById('pt-dept')?.value   || '';
  try {
    const pts = await api(`/api/patients?q=${encodeURIComponent(q)}&status=${encodeURIComponent(st)}&dept=${encodeURIComponent(dp)}`);
    document.getElementById('pt-count').textContent = `${pts.length} patients`;
    document.getElementById('pt-body').innerHTML = pts.map(p => `
      <tr>
        <td><span style="font-family:'JetBrains Mono',monospace;font-size:12px;color:var(--accent)">${p.patient_id}</span></td>
        <td><div class="td-flex">
          <div class="mini-avatar" style="background:${colorFor(p.id)}">${initials(p.full_name)}</div>
          <div><div class="td-name">${p.full_name}</div><div style="font-size:11px;color:var(--text-dim)">${p.blood_group}</div></div>
        </div></td>
        <td>${p.age} / ${p.gender}</td>
        <td><span class="badge badge-blue">${p.department}</span></td>
        <td>${p.condition}</td>
        <td>${p.doctor}</td>
        <td><span class="badge ${statusBadge(p.status)}">${p.status}</span></td>
        <td>
          <button class="btn btn-sm btn-outline" onclick="viewPatient(${p.id})">👁 View</button>
          <button class="btn btn-sm btn-danger"  onclick="deletePatient(${p.id})">🗑</button>
        </td>
      </tr>`).join('');
  } catch(e) { toast('Error loading patients', 'error'); }
}

async function savePatient() {
  const body = {
    first_name:  document.getElementById('pf-fname').value.trim(),
    last_name:   document.getElementById('pf-lname').value.trim(),
    age:         document.getElementById('pf-age').value,
    gender:      document.getElementById('pf-gender').value,
    blood_group: document.getElementById('pf-blood').value,
    phone:       document.getElementById('pf-phone').value,
    department:  document.getElementById('pf-dept').value,
    doctor:      document.getElementById('pf-doctor').value,
    status:      document.getElementById('pf-status').value,
    condition:   document.getElementById('pf-condition').value,
    address:     document.getElementById('pf-address').value,
  };
  if (!body.first_name || !body.last_name) { toast('First and last name required', 'error'); return; }
  try {
    await api('/api/patients', 'POST', body);
    closeModal('patientModal');
    loadPatients();
    toast(`Patient ${body.first_name} ${body.last_name} registered`, 'success');
  } catch(e) { toast('Error saving patient', 'error'); }
}

async function deletePatient(id) {
  if (!confirm('Delete this patient?')) return;
  try {
    await api(`/api/patients/${id}`, 'DELETE');
    loadPatients();
    toast('Patient deleted', 'success');
  } catch(e) { toast('Error deleting patient', 'error'); }
}

async function viewPatient(id) {
  try {
    const p = await api(`/api/patients/${id}`);
    document.getElementById('detail-title').textContent = `${p.full_name} — ${p.patient_id}`;
    const c1 = colorFor(p.id), c2 = colorFor(p.id + 2);
    document.getElementById('detail-body').innerHTML = `
      <div style="display:flex;gap:20px;align-items:center;margin-bottom:20px">
        <div style="width:64px;height:64px;border-radius:50%;background:linear-gradient(135deg,${c1},${c2});display:flex;align-items:center;justify-content:center;font-size:22px;font-weight:700;flex-shrink:0">${initials(p.full_name)}</div>
        <div>
          <div style="font-size:20px;font-weight:700;color:var(--text)">${p.full_name}</div>
          <div style="font-size:13px;color:var(--text-muted);margin-top:4px">${p.age} yrs • ${p.gender} • Blood: <strong style="color:var(--danger)">${p.blood_group}</strong></div>
          <div style="margin-top:8px"><span class="badge ${statusBadge(p.status)}">${p.status}</span></div>
        </div>
      </div>
      <div class="form-grid" style="gap:12px">
        ${infoCell('🏥 Department', p.department)}
        ${infoCell('🩺 Doctor', p.doctor)}
        ${infoCell('🤒 Condition', p.condition)}
        ${infoCell('📞 Phone', p.phone)}
        ${infoCell('🏠 Address', p.address)}
        ${infoCell('🆔 Patient ID', p.patient_id)}
      </div>`;
    openModal('detailModal');
  } catch(e) { toast('Error loading patient', 'error'); }
}

function infoCell(label, val) {
  return `<div style="background:var(--surface2);border:1px solid var(--border);border-radius:8px;padding:12px">
    <div style="font-size:11px;color:var(--text-muted);margin-bottom:4px">${label}</div>
    <div style="font-size:14px;font-weight:500;color:var(--text)">${val || '—'}</div>
  </div>`;
}

// ── APPOINTMENTS ─────────────────────────────────────────
async function loadAppointments() {
  const q  = document.getElementById('ap-search')?.value || '';
  const st = document.getElementById('ap-status')?.value || '';
  try {
    const appts = await api(`/api/appointments?q=${encodeURIComponent(q)}&status=${encodeURIComponent(st)}`);
    document.getElementById('ap-body').innerHTML = appts.map(a => `
      <tr>
        <td><span style="font-family:'JetBrains Mono',monospace;font-size:12px;color:var(--accent)">${a.appt_id}</span></td>
        <td class="td-name">${a.patient_name}</td>
        <td>${a.doctor_name}</td>
        <td><span style="font-family:'JetBrains Mono',monospace;font-size:12px">${a.date} ${a.time}</span></td>
        <td><span class="badge badge-blue">${a.appt_type}</span></td>
        <td><span class="badge ${statusBadge(a.status)}">${a.status}</span></td>
        <td>
          ${a.status!=='Completed'?`<button class="btn btn-sm btn-outline" onclick="markApptDone(${a.id})">✓ Done</button>`:''}
          <button class="btn btn-sm btn-danger" onclick="deleteAppt(${a.id})">🗑</button>
        </td>
      </tr>`).join('');
  } catch(e) { toast('Error loading appointments', 'error'); }
}

async function saveAppt() {
  const body = {
    patient_name: document.getElementById('af-patient').value,
    doctor_name:  document.getElementById('af-doctor').value,
    date:         document.getElementById('af-date').value,
    time:         document.getElementById('af-time').value,
    appt_type:    document.getElementById('af-type').value,
    status:       document.getElementById('af-status').value,
    notes:        document.getElementById('af-notes').value,
  };
  if (!body.date || !body.time) { toast('Date and time required', 'error'); return; }
  try {
    await api('/api/appointments', 'POST', body);
    closeModal('apptModal');
    loadAppointments();
    toast('Appointment scheduled', 'success');
  } catch(e) { toast('Error saving appointment', 'error'); }
}

async function markApptDone(id) {
  try {
    await api(`/api/appointments/${id}`, 'PUT', {status: 'Completed'});
    loadAppointments();
    toast('Marked as completed', 'success');
  } catch(e) { toast('Error updating appointment', 'error'); }
}

async function deleteAppt(id) {
  if (!confirm('Delete this appointment?')) return;
  try {
    await api(`/api/appointments/${id}`, 'DELETE');
    loadAppointments();
    toast('Appointment deleted', 'success');
  } catch(e) { toast('Error deleting appointment', 'error'); }
}

// ── DOCTORS ──────────────────────────────────────────────
async function loadDoctors() {
  const q  = document.getElementById('dr-search')?.value || '';
  const sp = document.getElementById('dr-spec')?.value   || '';
  try {
    const docs = await api(`/api/doctors?q=${encodeURIComponent(q)}&spec=${encodeURIComponent(sp)}`);
    const availBadge = a => a==='Available'?'badge-green':a==='On Leave'?'badge-amber':'badge-red';
    document.getElementById('dr-grid').innerHTML = docs.map(d => {
      const c = colorFor(d.id);
      return `<div class="doctor-card">
        <div class="doctor-avatar" style="background:${c}22;border-color:${c}44;color:${c}">${d.first_name[0]}${d.last_name[0]}</div>
        <div class="doctor-name">${d.full_name}</div>
        <div class="doctor-spec">${d.specialization}</div>
        <div style="margin-bottom:8px"><span class="badge ${availBadge(d.availability)}">${d.availability}</span></div>
        <div class="doctor-meta">${d.qualification} · ${d.experience} yrs</div>
        <div class="doctor-meta" style="margin-top:4px">⏰ ${d.shift} · ${d.phone}</div>
        <button class="btn btn-sm btn-danger" style="margin-top:12px" onclick="deleteDoctor(${d.id})">Remove</button>
      </div>`;
    }).join('');
  } catch(e) { toast('Error loading doctors', 'error'); }
}

async function saveDoctor() {
  const body = {
    first_name:     document.getElementById('df-fname').value.trim(),
    last_name:      document.getElementById('df-lname').value.trim(),
    specialization: document.getElementById('df-spec').value,
    qualification:  document.getElementById('df-qual').value,
    experience:     document.getElementById('df-exp').value,
    phone:          document.getElementById('df-phone').value,
    availability:   document.getElementById('df-avail').value,
    shift:          document.getElementById('df-shift').value,
  };
  if (!body.first_name || !body.last_name) { toast('Name required', 'error'); return; }
  try {
    await api('/api/doctors', 'POST', body);
    closeModal('doctorModal');
    loadDoctors();
    toast(`Dr. ${body.first_name} ${body.last_name} added`, 'success');
  } catch(e) { toast('Error saving doctor', 'error'); }
}

async function deleteDoctor(id) {
  if (!confirm('Remove this doctor?')) return;
  try {
    await api(`/api/doctors/${id}`, 'DELETE');
    loadDoctors();
    toast('Doctor removed', 'success');
  } catch(e) { toast('Error deleting doctor', 'error'); }
}

// ── WARDS ────────────────────────────────────────────────
async function loadWards() {
  try {
    const wards = await api('/api/wards');
    let totalAvail = 0, totalOcc = 0;
    document.getElementById('wards-container').innerHTML = wards.map(w => {
      totalAvail += w.available; totalOcc += w.occupied;
      const beds = [
        ...Array(w.occupied).fill('occupied'),
        ...Array(w.maintenance).fill('maintenance'),
        ...Array(w.available).fill('available'),
      ];
      return `<div class="card" style="margin-bottom:20px">
        <div class="card-header">
          <div class="card-title">🛏️ ${w.name}</div>
          <div style="font-size:13px;color:var(--text-muted)">
            <span style="color:var(--danger)">${w.occupied} occupied</span> ·
            <span style="color:var(--success)">${w.available} available</span>
          </div>
        </div>
        <div class="card-body">
          <div class="bed-grid">
            ${beds.map((s,i) => `
              <div class="bed-cell ${s}" title="Bed ${i+1} — ${s}">
                <span>${s==='occupied'?'🛏️':s==='maintenance'?'🔧':'✅'}</span>
                <span class="bed-num">${String(i+1).padStart(2,'0')}</span>
              </div>`).join('')}
          </div>
        </div>
      </div>`;
    }).join('');
    document.getElementById('w-avail').textContent = totalAvail;
    document.getElementById('w-occ').textContent   = totalOcc;
  } catch(e) { toast('Error loading wards', 'error'); }
}

// ── PHARMACY ─────────────────────────────────────────────
async function loadPharmacy() {
  const q   = document.getElementById('ph-search')?.value || '';
  const cat = document.getElementById('ph-cat')?.value    || '';
  try {
    const meds = await api(`/api/pharmacy?q=${encodeURIComponent(q)}&cat=${encodeURIComponent(cat)}`);
    document.getElementById('ph-body').innerHTML = meds.map(m => `
      <tr>
        <td><span style="font-family:'JetBrains Mono',monospace;font-size:12px;color:var(--accent)">${m.med_id}</span></td>
        <td class="td-name">${m.name}</td>
        <td><span class="badge badge-blue">${m.category}</span></td>
        <td>${m.stock} units</td>
        <td>${rupee(m.unit_price)}</td>
        <td>${m.expiry_date}</td>
        <td><span class="badge ${m.stock_status==='Critical'?'badge-red':m.stock_status==='Low'?'badge-amber':'badge-green'}">${m.stock_status}</span></td>
        <td>
          <button class="btn btn-sm btn-outline" onclick="restockMed(${m.id})">+ Restock</button>
          <button class="btn btn-sm btn-danger"  onclick="deleteMed(${m.id})">🗑</button>
        </td>
      </tr>`).join('');
  } catch(e) { toast('Error loading pharmacy', 'error'); }
}

async function saveMedicine() {
  const body = {
    name:         document.getElementById('mf-name').value.trim(),
    category:     document.getElementById('mf-cat').value,
    stock:        document.getElementById('mf-stock').value,
    unit_price:   document.getElementById('mf-price').value,
    expiry_date:  document.getElementById('mf-expiry').value,
    manufacturer: document.getElementById('mf-mfr').value,
  };
  if (!body.name) { toast('Medicine name required', 'error'); return; }
  try {
    await api('/api/pharmacy', 'POST', body);
    closeModal('pharmaModal');
    loadPharmacy();
    toast(`${body.name} added to inventory`, 'success');
  } catch(e) { toast('Error saving medicine', 'error'); }
}

async function restockMed(id) {
  try {
    await api(`/api/pharmacy/${id}/restock`, 'PUT', {qty: 50});
    loadPharmacy();
    toast('Restocked +50 units', 'success');
  } catch(e) { toast('Error restocking', 'error'); }
}

async function deleteMed(id) {
  if (!confirm('Delete this medicine?')) return;
  try {
    await api(`/api/pharmacy/${id}`, 'DELETE');
    loadPharmacy();
    toast('Medicine removed', 'success');
  } catch(e) { toast('Error deleting medicine', 'error'); }
}

// ── BILLING ──────────────────────────────────────────────
async function loadBilling() {
  const q  = document.getElementById('bi-search')?.value || '';
  const st = document.getElementById('bi-status')?.value || '';
  try {
    const bills = await api(`/api/billing?q=${encodeURIComponent(q)}&status=${encodeURIComponent(st)}`);
    const pending = bills.filter(b => b.status !== 'Paid').reduce((s,b) => s + b.amount, 0);
    document.getElementById('bi-pending').textContent = rupee(pending);
    document.getElementById('bi-body').innerHTML = bills.map(b => `
      <tr>
        <td><span style="font-family:'JetBrains Mono',monospace;font-size:12px;color:var(--accent)">${b.bill_id}</span></td>
        <td class="td-name">${b.patient_name}</td>
        <td>${b.date}</td>
        <td style="max-width:160px;overflow:hidden;text-overflow:ellipsis">${b.services}</td>
        <td style="font-weight:600;color:var(--text)">${rupee(b.amount)}</td>
        <td><span class="badge ${b.status==='Paid'?'badge-green':b.status==='Overdue'?'badge-red':'badge-amber'}">${b.status}</span></td>
        <td>
          ${b.status!=='Paid'?`<button class="btn btn-sm btn-outline" onclick="payBill(${b.id})">💳 Pay</button>`:''}
          <button class="btn btn-sm btn-danger" onclick="deleteBill(${b.id})">🗑</button>
        </td>
      </tr>`).join('');
  } catch(e) { toast('Error loading billing', 'error'); }
}

async function saveBill() {
  const body = {
    patient_name: document.getElementById('bf-patient').value,
    date:         document.getElementById('bf-date').value || new Date().toISOString().slice(0,10),
    services:     document.getElementById('bf-services').value,
    amount:       document.getElementById('bf-amount').value,
    status:       document.getElementById('bf-status').value,
    payment_mode: document.getElementById('bf-mode').value,
  };
  if (!body.amount) { toast('Amount required', 'error'); return; }
  try {
    await api('/api/billing', 'POST', body);
    closeModal('billModal');
    loadBilling();
    toast('Bill generated', 'success');
  } catch(e) { toast('Error generating bill', 'error'); }
}

async function payBill(id) {
  try {
    await api(`/api/billing/${id}/pay`, 'PUT');
    loadBilling();
    toast('Bill marked as paid ✓', 'success');
  } catch(e) { toast('Error updating bill', 'error'); }
}

async function deleteBill(id) {
  if (!confirm('Delete this bill?')) return;
  try {
    await api(`/api/billing/${id}`, 'DELETE');
    loadBilling();
    toast('Bill deleted', 'success');
  } catch(e) { toast('Error deleting bill', 'error'); }
}

// ── LAB ──────────────────────────────────────────────────
async function loadLab() {
  const q  = document.getElementById('lb-search')?.value || '';
  const st = document.getElementById('lb-status')?.value || '';
  try {
    const orders = await api(`/api/lab?q=${encodeURIComponent(q)}&status=${encodeURIComponent(st)}`);
    document.getElementById('lb-body').innerHTML = orders.map(o => `
      <tr>
        <td><span style="font-family:'JetBrains Mono',monospace;font-size:12px;color:var(--accent)">${o.order_id}</span></td>
        <td class="td-name">${o.patient_name}</td>
        <td>${o.test_name}</td>
        <td>${o.doctor_name}</td>
        <td>${o.ordered_date}</td>
        <td><span class="badge ${statusBadge(o.priority)}">${o.priority}</span></td>
        <td><span class="badge ${statusBadge(o.status)}">${o.status}</span></td>
        <td style="max-width:140px;overflow:hidden;text-overflow:ellipsis;color:var(--text)">${o.result}</td>
        <td>
          ${o.status==='Pending'?`<button class="btn btn-sm btn-outline" onclick="processLab(${o.id})">▶ Process</button>`:''}
          ${o.status==='Processing'?`<button class="btn btn-sm btn-primary btn-sm" onclick="completeLab(${o.id})">✓ Complete</button>`:''}
        </td>
      </tr>`).join('');
  } catch(e) { toast('Error loading lab orders', 'error'); }
}

async function saveLabOrder() {
  const body = {
    patient_name: document.getElementById('lf-patient').value,
    doctor_name:  document.getElementById('lf-doctor').value,
    test_name:    document.getElementById('lf-test').value,
    priority:     document.getElementById('lf-priority').value,
    notes:        document.getElementById('lf-notes').value,
  };
  try {
    await api('/api/lab', 'POST', body);
    closeModal('labModal');
    loadLab();
    toast('Lab order submitted', 'success');
  } catch(e) { toast('Error submitting lab order', 'error'); }
}

async function processLab(id) {
  try {
    await api(`/api/lab/${id}/process`, 'PUT');
    loadLab();
    toast('Test processing started', 'success');
  } catch(e) { toast('Error updating lab order', 'error'); }
}

async function completeLab(id) {
  const result = prompt('Enter test result:', 'Results available — see report');
  if (!result) return;
  try {
    await api(`/api/lab/${id}/complete`, 'PUT', {result});
    loadLab();
    toast('Lab result recorded', 'success');
  } catch(e) { toast('Error completing lab order', 'error'); }
}

// ── GLOBAL SEARCH ─────────────────────────────────────────
document.getElementById('globalSearch').addEventListener('input', async function() {
  const q = this.value.trim();
  if (!q || q.length < 2) return;
  try {
    const pts = await api(`/api/patients?q=${encodeURIComponent(q)}`);
    if (pts.length > 0) viewPatient(pts[0].id);
  } catch(e) {}
});

// ── INIT ──────────────────────────────────────────────────
loadDashboard();
