const form = document.querySelector('#lookup')
const result = document.querySelector('#answer')

form.addEventListener('submit', async (event) => {
  event.preventDefault()
  const topic = new FormData(form).get('q')
  result.textContent = 'Looking up…'
  try {
    const query = new URLSearchParams({ q: topic })
    const response = await fetch('/ask.php?' + query)
    if (!response.ok) throw new Error('Lookup failed')
    const { answer } = await response.json()
    result.textContent = answer ?? 'No information found.'
  } catch {
    result.textContent = 'Lookup is unavailable. Try again.'
  }
})
