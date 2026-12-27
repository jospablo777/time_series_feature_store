// The chart that you can move, in "One wrong date". You choose the day of a question, and you see what a
// feature store answers. With the switch, each week has the date of its first day, like in our version of
// 2025, and the answer includes days that haven't happened yet.
//
// The page brings the bottles that Fareway bought each week. We calculate the averages here, with the same
// windows as transformers/compute_sales_history.sql.
(() => {
  const DAY = 24 * 60 * 60 * 1000;
  const BEFORE = 52;   // The first weeks aren't in the chart. The average of 52 weeks needs them
  const HIGHEST = 2000;
  const WINDOWS = [[1, "bottles_last_week"], [4, "bottles_avg_4w"], [13, "bottles_avg_13w"], [52, "bottles_avg_52w"]];

  // Without UTC, a reader in Monterrey would see the Sunday before each Monday
  const format = (options) => {
    const formatter = new Intl.DateTimeFormat("en-US", { ...options, timeZone: "UTC" });
    return (time) => formatter.format(time);
  };
  const complete = format({ weekday: "long", month: "long", day: "numeric", year: "numeric" });
  const short = format({ weekday: "long", month: "long", day: "numeric" });
  const month = format({ month: "short" });
  const monthAndYear = format({ month: "short", year: "numeric" });

  const number = (value, digits) =>
    value.toLocaleString("en-US", { minimumFractionDigits: digits, maximumFractionDigits: digits });

  function start(box) {
    const bottles = box.dataset.bottles.split(",").map(Number);
    const days = (bottles.length - BEFORE) * 7;
    const firstDay = Date.parse(box.dataset.firstWeek) + BEFORE * 7 * DAY;
    const place = (day) => `${(100 * day) / days}%`;
    const average = (last, weeks) =>
      bottles.slice(last + 1 - weeks, last + 1).reduce((sum, value) => sum + value, 0) / weeks;

    // One unit of the drawing is a day, so a week takes 7
    const bars = bottles.slice(BEFORE).map((value, week) => {
      const height = (180 * value) / HIGHEST;
      return `<rect x="${week * 7 + 0.7}" y="${180 - height}" width="5.6" height="${height}" rx="0.8"/>`;
    });

    // The name of a month goes on its first day, every three months
    const months = [];
    for (let day = 0; day < days - 20; day++) {
      const time = firstDay + day * DAY, date = new Date(time);
      if (date.getUTCDate() === 1 && date.getUTCMonth() % 3 === 0) {
        const name = date.getUTCMonth() === 0 ? monthAndYear(time) : month(time);
        months.push(`<span style="left:${place(day)}">${name}</span>`);
      }
    }
    const christmas = bottles.lastIndexOf(Math.max(...bottles.slice(BEFORE))) - BEFORE;

    box.innerHTML = `
      <div class="top">
        <p>We ask on <strong class="question"></strong></p>
        <label><input type="checkbox" role="switch"> With the wrong date</label>
      </div>
      <p class="title">Bottles of cream liqueur per week, Fareway</p>
      <div class="stage" data-prevent-swipe>
      <div class="chart">
        ${[500, 1000, 1500].map((level) => `<i style="bottom:${(100 * level) / HIGHEST}%"><span>${number(level, 0)}</span></i>`).join("")}
        <div class="future"><p>the future<span>, nobody knows it yet</span></p></div>
        <svg viewBox="0 0 ${days} 180" preserveAspectRatio="none" aria-hidden="true">${bars.join("")}</svg>
        <span class="christmas" style="left:${place(christmas * 7 + 7)}">Christmas: ${number(Math.max(...bottles.slice(BEFORE)), 0)}</span>
        <div class="today"></div>
      </div>
      <input type="range" min="0" max="${days - 1}" step="1" aria-label="The day of the question">
      <div class="months" aria-hidden="true">${months.join("")}</div>
      </div>
      <output></output>
      <dl>${WINDOWS.map(([, name]) => `<div><dt>${name}</dt><dd></dd><dd class="right"></dd></div>`).join("")}</dl>`;

    const find = (selector) => box.querySelector(selector);
    const slider = find("[type=range]"), wrong = find("[type=checkbox]"), chart = find(".chart");
    const rectangles = box.querySelectorAll("rect"), cards = box.querySelectorAll("dl > div");

    function update() {
      const day = Number(slider.value);
      const week = Math.floor(day / 7);                       // The one we are living that day
      const lastRight = BEFORE + week - 1;                    // The last one that already ended
      const last = wrong.checked ? lastRight + 1 : lastRight;
      const monday = firstDay + week * 7 * DAY, sunday = monday + 6 * DAY;
      const left = week * 7 + 6 - day;                        // Days of this week that haven't happened

      find(".question").textContent = complete(firstDay + day * DAY);
      slider.setAttribute("aria-valuetext", complete(firstDay + day * DAY));
      find(".today").style.left = find(".future").style.left = place(day + 0.5);
      find(".christmas").hidden = last - BEFORE < christmas;

      rectangles.forEach((bar, position) => {
        const ago = last - BEFORE - position;
        const [weeks] = WINDOWS.find(([weeks]) => ago < weeks) ?? ["older"];
        bar.setAttribute("class", ago < 0 ? "unknown" : `w${weeks}`);
      });

      cards.forEach((card, position) => {
        const [weeks] = WINDOWS[position], digits = weeks === 1 ? 0 : 1;
        const [value, right] = card.querySelectorAll("dd");
        value.textContent = number(average(last, weeks), digits);
        right.textContent = wrong.checked ? `the right one: ${number(average(lastRight, weeks), digits)}` : "";
      });

      box.classList.toggle("wrong", wrong.checked);
      const row = `The feature store answers with the row of <strong>${short(monday)}</strong>.`;
      const missing = left === 0
        ? "ends today. On any other day, you would see the future."
        : `ends on ${short(sunday)}, and <strong>${left} of its days ${left === 1 ? "hasn't" : "haven't"} happened yet</strong>.`;
      find("output").innerHTML = wrong.checked
        ? `${row} With the wrong date, it has the week that ${missing}`
        : `${row} Its last week ended on ${short(monday - DAY)}, so everything in it had already happened.`;
    }

    // You can also press on the chart and move the day from there
    const move = (event) => {
      const area = chart.getBoundingClientRect();
      slider.value = Math.floor((days * (event.clientX - area.left)) / area.width);
      update();
    };
    chart.addEventListener("pointerdown", (event) => { chart.setPointerCapture(event.pointerId); move(event); });
    chart.addEventListener("pointermove", (event) => { if (chart.hasPointerCapture(event.pointerId)) move(event); });

    // In the presentation, the arrows have to change the slide again after you use the mouse
    box.addEventListener("pointerup", () => { if (window.Reveal) setTimeout(() => document.activeElement.blur()); });

    slider.addEventListener("input", update);
    wrong.addEventListener("change", update);

    // We begin on the Monday of Christmas week. With the wrong date, its 1,826 bottles are already there
    slider.value = Math.round((Date.UTC(2025, 11, 22) - firstDay) / DAY);
    update();
  }

  document.querySelectorAll(".time-travel").forEach(start);
})();
