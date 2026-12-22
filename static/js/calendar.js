// After HTMX has shown another day of the calendar (RF-11), keep keyboard and screen reader
// users in place (U3): the tab title names the new day and the focus moves to its date,
// which screen readers then read aloud. Without JavaScript the links reload the page instead.
document.addEventListener("htmx:afterSettle", function () {
  const calendar = document.getElementById("calendar");
  if (!calendar) {
    return;
  }
  if (calendar.dataset.title) {
    document.title = calendar.dataset.title;
  }
  const heading = document.getElementById("calendar-day");
  if (heading) {
    heading.focus();
  }
});

// Visual only (final review D22): while the pointer or the keyboard focus is on a free cell,
// light up every quarter of the slot that cell would book (1 h or 1 h 30), not just the first.
// Nothing changes for the links or for screen readers; without JavaScript the cells look as before.
(function () {
  const LIT = ["slot-preview", "slot-preview-start", "slot-preview-end"];
  let lit = [];

  // The grid as rows and columns, taking cells that span several rows or columns into account.
  function tableGrid(table) {
    const grid = [];
    const place = new Map();
    Array.from(table.tBodies[0].rows).forEach(function (row, r) {
      grid[r] = grid[r] || [];
      let c = 0;
      Array.from(row.cells).forEach(function (cell) {
        while (grid[r][c]) {
          c += 1;
        }
        place.set(cell, { row: r, col: c });
        for (let i = 0; i < cell.rowSpan; i += 1) {
          grid[r + i] = grid[r + i] || [];
          for (let j = 0; j < cell.colSpan; j += 1) {
            grid[r + i][c + j] = cell;
          }
        }
        c += cell.colSpan;
      });
    });
    return { grid: grid, place: place };
  }

  // How many quarters the slot lasts, read from the times the link already names ("18:00–19:00").
  function quarters(link) {
    const match = link.textContent.match(/(\d{2}):(\d{2})\D+(\d{2}):(\d{2})/);
    if (!match) {
      return 1;
    }
    const start = Number(match[1]) * 60 + Number(match[2]);
    const end = Number(match[3]) * 60 + Number(match[4]);
    return Math.max(1, Math.round((end - start) / 15));
  }

  function clear() {
    lit.forEach(function (cell) {
      cell.classList.remove.apply(cell.classList, LIT);
    });
    lit = [];
  }

  function show(link) {
    clear();
    const cell = link.closest("td.cell-free");
    const table = link.closest("table.calendar");
    if (!cell || !table) {
      return;
    }
    const map = tableGrid(table);
    const at = map.place.get(cell);
    const count = quarters(link);
    for (let i = 0; i < count; i += 1) {
      const row = map.grid[at.row + i];
      const next = row && row[at.col];
      if (!next || !next.classList.contains("cell-free")) {
        break;
      }
      next.classList.add("slot-preview");
      lit.push(next);
    }
    if (lit.length) {
      lit[0].classList.add("slot-preview-start");
      lit[lit.length - 1].classList.add("slot-preview-end");
    }
  }

  function freeLink(target) {
    return target instanceof Element ? target.closest("table.calendar td.cell-free a") : null;
  }

  document.addEventListener("pointerover", function (event) {
    const link = freeLink(event.target);
    if (link) {
      show(link);
    }
  });
  document.addEventListener("pointerout", function (event) {
    if (freeLink(event.target) && !freeLink(event.relatedTarget)) {
      clear();
    }
  });
  document.addEventListener("focusin", function (event) {
    const link = freeLink(event.target);
    if (link) {
      show(link);
    } else {
      clear();
    }
  });
  // A new day replaces the grid: nothing stays lit.
  document.addEventListener("htmx:beforeSwap", clear);
})();
