document.addEventListener("DOMContentLoaded", () => {
  const payload = document.getElementById("dashboard-data");
  if (!payload) return;
  const data = JSON.parse(payload.textContent);
  let charts = [];
  const styles = getComputedStyle(document.documentElement);
  const palette = ["#a58bff", "#72a6ff", "#65d9b2", "#efbd70", "#e789c9", "#8290a4"];

  const canvasContext = (id) => {
    const canvas = document.getElementById(id);
    if (!canvas) return null;
    const width = canvas.clientWidth;
    const height = canvas.clientHeight;
    if (!width || !height) return null;
    const ratio = window.devicePixelRatio || 1;
    canvas.width = width * ratio;
    canvas.height = height * ratio;
    const context = canvas.getContext("2d");
    context.scale(ratio, ratio);
    context.clearRect(0, 0, width, height);
    context.font = '10px "DM Sans", sans-serif';
    context.fillStyle = styles.getPropertyValue("--muted").trim() || "#858391";
    return { context, width, height };
  };
  const emptyLabel = (ctx, width, height) => {
    ctx.textAlign = "center";
    ctx.fillText("No recorded data yet", width / 2, height / 2);
  };
  const fallbackBars = (id, labels, values, colors, horizontal = false) => {
    const area = canvasContext(id);
    if (!area) return;
    const { context: ctx, width, height } = area;
    if (!values.some((value) => value > 0)) return emptyLabel(ctx, width, height);
    const max = Math.max(...values, 1);
    if (horizontal) {
      const labelWidth = Math.min(115, width * .4);
      const valueWidth = 34;
      const top = 7;
      const rowHeight = Math.min(28, (height - top) / Math.max(labels.length, 1));
      labels.forEach((label, index) => {
        const y = top + index * rowHeight;
        const value = values[index];
        ctx.textAlign = "left";
        ctx.fillStyle = styles.getPropertyValue("--muted").trim() || "#858391";
        ctx.fillText(label.length > 20 ? `${label.slice(0, 18)}…` : label, 0, y + 13);
        const x = labelWidth;
        const barWidth = Math.max(0, width - labelWidth - valueWidth - 8);
        ctx.fillStyle = styles.getPropertyValue("--chart-grid").trim() || "rgba(255,255,255,.07)";
        ctx.fillRect(x, y + 4, barWidth, 10);
        ctx.fillStyle = colors[index % colors.length];
        ctx.beginPath();
        ctx.roundRect(x, y + 4, barWidth * value / max, 10, 4);
        ctx.fill();
        ctx.textAlign = "right";
        ctx.fillStyle = styles.getPropertyValue("--text").trim() || "#e7e5ee";
        ctx.fillText(`${value}`, width, y + 13);
      });
      return;
    }
    const left = 28, right = 8, top = 10, bottom = 23;
    const slot = (width - left - right) / values.length;
    const usable = height - top - bottom;
    ctx.strokeStyle = styles.getPropertyValue("--chart-grid").trim() || "rgba(255,255,255,.07)";
    ctx.beginPath();
    ctx.moveTo(left, height - bottom);
    ctx.lineTo(width - right, height - bottom);
    ctx.stroke();
    values.forEach((value, index) => {
      const barWidth = Math.min(36, slot * .48);
      const barHeight = usable * value / max;
      const x = left + slot * index + (slot - barWidth) / 2;
      const y = height - bottom - barHeight;
      ctx.fillStyle = colors[index % colors.length];
      ctx.beginPath();
      ctx.roundRect(x, y, barWidth, barHeight, 4);
      ctx.fill();
      ctx.textAlign = "center";
      ctx.fillStyle = styles.getPropertyValue("--muted").trim() || "#858391";
      ctx.fillText(labels[index].length > 10 ? `${labels[index].slice(0, 9)}…` : labels[index], x + barWidth / 2, height - 7);
    });
  };
  const fallbackDoughnut = () => {
    const area = canvasContext("opportunityChart");
    if (!area) return;
    const { context: ctx, width, height } = area;
    const total = data.recommendation_counts.reduce((sum, value) => sum + value, 0);
    if (!total) return emptyLabel(ctx, width, height);
    const x = width / 2, y = height * .42, radius = Math.min(width * .21, height * .34);
    let start = -Math.PI / 2;
    data.recommendation_counts.forEach((value, index) => {
      const end = start + Math.PI * 2 * value / total;
      ctx.beginPath();
      ctx.arc(x, y, radius, start, end);
      ctx.arc(x, y, radius * .67, end, start, true);
      ctx.closePath();
      ctx.fillStyle = palette[index];
      ctx.fill();
      start = end;
    });
    ctx.textAlign = "center";
    ctx.fillStyle = styles.getPropertyValue("--text").trim() || "#e7e5ee";
    ctx.font = '600 16px "Space Grotesk", sans-serif';
    ctx.fillText(`${total}`, x, y + 5);
    ctx.font = '9px "DM Sans", sans-serif';
    ctx.fillStyle = styles.getPropertyValue("--muted").trim() || "#858391";
    const legendY = height - 7;
    const totalWidth = data.recommendations.reduce((sum, label) => sum + Math.min(label.length * 5 + 15, 91), 0);
    let cursor = (width - totalWidth) / 2;
    data.recommendations.forEach((label, index) => {
      ctx.fillStyle = palette[index];
      ctx.fillRect(cursor, legendY - 7, 6, 6);
      ctx.fillStyle = styles.getPropertyValue("--muted").trim() || "#858391";
      ctx.textAlign = "left";
      ctx.fillText(label, cursor + 9, legendY);
      cursor += Math.min(label.length * 5 + 15, 91);
    });
  };
  const fallbackTrend = () => {
    const area = canvasContext("trendChart");
    if (!area) return;
    const { context: ctx, width, height } = area;
    const sets = [
      { values: data.weekly_spent, color: "#72a6ff" },
      { values: data.weekly_saved, color: "#65d9b2" },
    ];
    const max = Math.max(...sets.flatMap((set) => set.values), 1);
    const left = 29, right = 7, top = 10, bottom = 26;
    const chartWidth = width - left - right, chartHeight = height - top - bottom;
    ctx.strokeStyle = styles.getPropertyValue("--chart-grid").trim() || "rgba(255,255,255,.07)";
    ctx.beginPath();
    ctx.moveTo(left, top);
    ctx.lineTo(left, height - bottom);
    ctx.lineTo(width - right, height - bottom);
    ctx.stroke();
    sets.forEach((set) => {
      ctx.strokeStyle = set.color;
      ctx.lineWidth = 2;
      ctx.beginPath();
      set.values.forEach((value, index) => {
        const x = left + chartWidth * index / Math.max(set.values.length - 1, 1);
        const y = top + chartHeight * (1 - value / max);
        if (index === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      });
      ctx.stroke();
    });
    const step = Math.max(1, Math.ceil(data.weekly_labels.length / 4));
    ctx.textAlign = "center";
    data.weekly_labels.forEach((label, index) => {
      if (index % step !== 0 && index !== data.weekly_labels.length - 1) return;
      const x = left + chartWidth * index / Math.max(data.weekly_labels.length - 1, 1);
      ctx.fillStyle = styles.getPropertyValue("--muted").trim() || "#858391";
      ctx.fillText(label, x, height - 8);
    });
  };
  const drawFallback = () => {
    fallbackBars("categoryChart", data.categories, data.category_minutes.map((n) => +(n / 60).toFixed(1)), palette, true);
    fallbackDoughnut();
    fallbackTrend();
    fallbackBars("savingsChart", data.savings_labels, data.savings_minutes, [palette[0], palette[2]]);
  };
  const render = () => {
    charts.forEach((chart) => chart.destroy());
    charts = [];
    if (!window.Chart) {
      drawFallback();
      return;
    }
    const text = styles.getPropertyValue("--muted").trim() || "#858391";
    const grid = styles.getPropertyValue("--chart-grid").trim() || "rgba(255,255,255,.07)";
    const base = {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { labels: { color: text, usePointStyle: true, boxWidth: 7, padding: 18, font: { family: "DM Sans" } } } },
      scales: {
        x: { ticks: { color: text, font: { family: "DM Sans", size: 10 } }, grid: { color: grid, drawBorder: false } },
        y: { beginAtZero: true, ticks: { color: text, font: { family: "DM Sans", size: 10 } }, grid: { color: grid, drawBorder: false } },
      },
    };
    const make = (id, config) => {
      const canvas = document.getElementById(id);
      if (canvas) charts.push(new Chart(canvas, config));
    };
    make("categoryChart", {
      type: "bar",
      data: { labels: data.categories, datasets: [{ label: "Hours / week", data: data.category_minutes.map((n) => +(n / 60).toFixed(2)), backgroundColor: palette, borderRadius: 5, maxBarThickness: 26 }] },
      options: { ...base, indexAxis: "y", plugins: { ...base.plugins, legend: { display: false } }, scales: { x: { ...base.scales.x, title: { display: true, text: "Hours per week", color: text } }, y: base.scales.y } },
    });
    make("opportunityChart", {
      type: "doughnut",
      data: { labels: data.recommendations, datasets: [{ data: data.recommendation_counts, backgroundColor: palette.slice(0, 4), borderColor: styles.getPropertyValue("--surface").trim(), borderWidth: 3, hoverOffset: 6 }] },
      options: { responsive: true, maintainAspectRatio: false, cutout: "69%", plugins: { legend: { position: "bottom", labels: { color: text, usePointStyle: true, boxWidth: 7, padding: 14, font: { family: "DM Sans", size: 10 } } } } },
    });
    make("trendChart", {
      type: "line",
      data: { labels: data.weekly_labels, datasets: [
        { label: "Time spent · logged", data: data.weekly_spent, borderColor: palette[1], backgroundColor: "rgba(114,166,255,.1)", fill: true, tension: .35, pointRadius: 2 },
        { label: "Time saved · logged", data: data.weekly_saved, borderColor: palette[2], backgroundColor: "rgba(101,217,178,.08)", fill: true, tension: .35, pointRadius: 2 },
      ] },
      options: { ...base, scales: { ...base.scales, y: { ...base.scales.y, title: { display: true, text: "Minutes", color: text } } } },
    });
    make("savingsChart", {
      type: "bar",
      data: { labels: data.savings_labels, datasets: [{ label: "Minutes", data: data.savings_minutes, backgroundColor: [palette[0], palette[2]], borderRadius: 6, maxBarThickness: 64 }] },
      options: { ...base, plugins: { ...base.plugins, legend: { display: false } }, scales: { ...base.scales, y: { ...base.scales.y, title: { display: true, text: "Minutes", color: text } } } },
    });
  };
  render();
  window.addEventListener("resize", render);
  window.addEventListener("amos-theme-change", render);
});
