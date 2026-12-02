const from = document.querySelector('#from');
const to = document.querySelector('#to');
const result = document.querySelector('#change');
const money = new Intl.NumberFormat('en-CA', {style: 'currency', currency: 'CAD', maximumFractionDigits: 0});
const query = new URLSearchParams(location.search);

function difference(left, right, field) {
  if (left[field] == null || right[field] == null) return null;
  return right[field] - left[field];
}

try {
  const response = await fetch('../data/city-hall.json');
  if (!response.ok) throw new Error('Source unavailable');
  const {years} = await response.json();
  for (const row of years) {
    for (const select of [from, to]) select.add(new Option(row.year, row.year));
  }
  const valid = year => years.some(row => row.year === year);
  from.value = valid(query.get('from')) ? query.get('from') : years.at(-2).year;
  to.value = valid(query.get('to')) ? query.get('to') : years.at(-1).year;
  function update(sync) {
    const left = years.find(row => row.year === from.value);
    const right = years.find(row => row.year === to.value);
    const land = difference(left, right, 'land');
    const improvements = difference(left, right, 'improvements');
    const total = land === null || improvements === null ? null : land + improvements;
    const amount = value => value === null ? 'unavailable' : money.format(value);
    result.textContent = `Change from ${left.year} to ${right.year} · Land ${amount(land)} · Improvements ${amount(improvements)} · Combined ${amount(total)}.`;
    if (sync) history.replaceState(null, '', '?' + new URLSearchParams({from: from.value, to: to.value}));
  }
  document.querySelector('#controls').hidden = false;
  for (const select of [from, to]) select.addEventListener('change', () => update(true));
  update(false);
} catch {
  result.textContent = 'Year selectors could not load. The complete annual records are available below.';
}
