const money = new Intl.NumberFormat("vi-VN", {
  style: "currency",
  currency: "VND",
  maximumFractionDigits: 0,
});

const palette = {
  overdue: "#dc2626",
  today: "#d97706",
  soon: "#2563eb",
  normal: "#16a34a",
  teal: "#0f766e",
  violet: "#7c3aed",
  slate: "#475569",
};

function setText(id, value) {
  document.getElementById(id).textContent = value;
}

function rowTemplate(customer) {
  return `
    <tr>
      <td>
        <span class="company">${customer.company_name}</span>
        <span class="muted">${customer.contact_name} - ${customer.city}</span>
      </td>
      <td>
        ${customer.interest}
        <span class="muted">${customer.note}</span>
      </td>
      <td>${customer.owner}</td>
      <td>${money.format(customer.deal_value_vnd)}</td>
      <td><span class="badge ${customer.alert_level}">${customer.alert_text}</span></td>
    </tr>
  `;
}

function setupCanvas(canvas) {
  const rect = canvas.getBoundingClientRect();
  const dpr = window.devicePixelRatio || 1;
  canvas.width = Math.max(1, Math.floor(rect.width * dpr));
  canvas.height = Math.max(1, Math.floor(rect.height * dpr));
  const ctx = canvas.getContext("2d");
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  return { ctx, width: rect.width, height: rect.height };
}

function drawDonut(items, summary) {
  const canvas = document.getElementById("statusChart");
  const { ctx, width, height } = setupCanvas(canvas);
  const total = items.reduce((sum, item) => sum + item.value_vnd, 0) || 1;
  const cx = width / 2;
  const cy = height / 2;
  const radius = Math.min(width, height) / 2 - 16;
  const inner = radius * 0.62;
  let start = -Math.PI / 2;

  ctx.clearRect(0, 0, width, height);
  items.forEach((item) => {
    const angle = (item.value_vnd / total) * Math.PI * 2;
    ctx.beginPath();
    ctx.arc(cx, cy, radius, start, start + angle);
    ctx.arc(cx, cy, inner, start + angle, start, true);
    ctx.closePath();
    ctx.fillStyle = palette[item.key] || palette.slate;
    ctx.fill();
    start += angle;
  });

  ctx.fillStyle = "#0f172a";
  ctx.font = "700 22px Arial";
  ctx.textAlign = "center";
  ctx.fillText(summary.total_customers, cx, cy - 3);
  ctx.fillStyle = "#64748b";
  ctx.font = "13px Arial";
  ctx.fillText("khách hàng", cx, cy + 20);

  document.getElementById("statusLegend").innerHTML = items.map((item) => `
    <div class="legend-row">
      <span class="legend-dot" style="background:${palette[item.key]}"></span>
      <span>${item.label} (${item.count})</span>
      <strong>${money.format(item.value_vnd)}</strong>
    </div>
  `).join("");
}

function drawBarChart(canvasId, items, labelKey, valueKey, color) {
  const canvas = document.getElementById(canvasId);
  const { ctx, width, height } = setupCanvas(canvas);
  const left = 96;
  const right = 24;
  const top = 18;
  const rowHeight = Math.max(34, (height - top - 22) / Math.max(items.length, 1));
  const maxValue = Math.max(...items.map((item) => item[valueKey]), 1);

  ctx.clearRect(0, 0, width, height);
  ctx.font = "13px Arial";
  ctx.textBaseline = "middle";

  items.forEach((item, index) => {
    const y = top + index * rowHeight + rowHeight / 2;
    const barWidth = ((width - left - right) * item[valueKey]) / maxValue;

    ctx.fillStyle = "#64748b";
    ctx.textAlign = "right";
    ctx.fillText(item[labelKey], left - 12, y);

    ctx.fillStyle = "#e6edf5";
    ctx.fillRect(left, y - 9, width - left - right, 18);

    ctx.fillStyle = color;
    ctx.fillRect(left, y - 9, barWidth, 18);

    ctx.fillStyle = "#0f172a";
    ctx.textAlign = "left";
    const valueText = valueKey.includes("value") ? money.format(item[valueKey]) : item[valueKey];
    ctx.fillText(valueText, left + barWidth + 8, y);
  });
}

async function loadDashboard() {
  const response = await fetch(`dashboard.json?t=${Date.now()}`);
  const data = await response.json();
  const summary = data.summary;

  setText("updatedAt", data.updated_at);
  setText("sourceFile", data.source_file);
  setText("needFollowUp", summary.need_follow_up);
  setText("overdue", summary.overdue);
  setText("today", summary.today);
  setText("hotCustomers", summary.hot_customers);
  setText("urgentValue", money.format(summary.urgent_value_vnd));
  setText("pipelineValue", money.format(summary.pipeline_value_vnd));
  setText("message", data.message);

  document.getElementById("customerRows").innerHTML = data.action_list.map(rowTemplate).join("") || `
    <tr>
      <td colspan="5">Chưa có dữ liệu. Hãy chạy worker.py.</td>
    </tr>
  `;

  drawDonut(data.charts.status_breakdown, summary);
  drawBarChart("ownerChart", data.charts.owner_workload, "owner", "need_follow_up", palette.teal);
  drawBarChart("sourceChart", data.charts.source_breakdown, "source", "value_vnd", palette.violet);
}

document.getElementById("refreshBtn").addEventListener("click", loadDashboard);
window.addEventListener("resize", loadDashboard);
loadDashboard();
setInterval(loadDashboard, 3000);
