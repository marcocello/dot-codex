<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Visitor information</title>
  <script src="/widget.js" defer></script>
</head>
<body>
  <main>
    <h1>Visitor information</h1>
    <form action="/ask.php" method="get" id="lookup">
      <label for="topic">Topic</label>
      <input id="topic" name="q" value="hours" maxlength="120" required>
      <button type="submit">Look up</button>
    </form>
    <output id="answer" aria-live="polite"></output>
  </main>
</body>
</html>
