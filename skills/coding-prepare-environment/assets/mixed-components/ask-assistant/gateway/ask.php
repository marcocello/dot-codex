<?php

header('Content-Type: application/json; charset=utf-8');
$topic = $_GET['q'] ?? '';
if (!is_string($topic) || trim($topic) === '' || strlen($topic) > 120) {
    http_response_code(400);
    echo json_encode(['error' => 'Enter a topic up to 120 bytes.']);
    exit;
}

$base = getenv('RETRIEVAL_URL') ?: 'http://retrieval-api:8000';
$query = http_build_query(['q' => trim($topic)]);
$context = stream_context_create(['http' => ['timeout' => 3, 'follow_location' => 0]]);
$reply = @file_get_contents($base . '/lookup?' . $query, false, $context);
if ($reply === false) {
    http_response_code(502);
    echo json_encode(['error' => 'Retrieval is unavailable.']);
    exit;
}
echo $reply;
