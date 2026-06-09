<?php
/*
  cliente.php — Cliente de Ollama en PHP (con cURL)
  -------------------------------------------------
  Equivalente al cliente Python, para usar Ollama desde PHP.

  Uso por línea de comandos:
    php cliente.php "¿Qué es un CRM?"

  Uso por web (formulario POST con campo 'mensaje'):
    php -S localhost:8000   y abre form.html
*/

$OLLAMA_URL = "http://localhost:11434/api/generate";
$MODELO = "qwen2.5:3b-instruct";

function preguntarOllama(string $url, string $modelo, string $prompt): array {
    $ch = curl_init($url);
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch, CURLOPT_POST, true);
    curl_setopt($ch, CURLOPT_HTTPHEADER, ["Content-Type: application/json"]);
    curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode([
        "model"  => $modelo,
        "prompt" => $prompt,
        "stream" => false,
    ]));
    curl_setopt($ch, CURLOPT_TIMEOUT, 120);

    $inicio = microtime(true);
    $response = curl_exec($ch);
    $segundos = round(microtime(true) - $inicio, 2);

    if ($response === false) {
        $err = curl_error($ch);
        curl_close($ch);
        return ["ok" => false, "error" => "No se pudo conectar con Ollama: $err"];
    }
    curl_close($ch);

    $json = json_decode($response, true);
    if (!is_array($json)) {
        return ["ok" => false, "error" => "Respuesta no válida de Ollama."];
    }
    return [
        "ok" => true,
        "respuesta" => trim($json["response"] ?? ""),
        "segundos" => $segundos,
    ];
}

// --- Modo web (POST) o CLI ---
if (php_sapi_name() !== "cli") {
    header("Content-Type: application/json; charset=utf-8");
    $mensaje = $_POST["mensaje"] ?? $_GET["mensaje"] ?? "";
    if (trim($mensaje) === "") {
        echo json_encode(["ok" => false, "error" => "Falta el parámetro 'mensaje'."]);
        exit;
    }
    echo json_encode(preguntarOllama($OLLAMA_URL, $MODELO, $mensaje), JSON_UNESCAPED_UNICODE);
    exit;
}

// CLI
$prompt = $argv[1] ?? "";
if ($prompt === "") {
    echo "Uso: php cliente.php \"tu pregunta\"\n";
    exit(1);
}
$res = preguntarOllama($OLLAMA_URL, $MODELO, $prompt);
if ($res["ok"]) {
    echo $res["respuesta"] . "\n";
    echo "[{$res['segundos']}s]\n";
} else {
    echo "[Error] {$res['error']}\n";
    exit(1);
}
