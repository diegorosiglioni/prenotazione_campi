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
