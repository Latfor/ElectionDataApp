# Minimal static file server for the NY Election Districts map.
# Usage:  powershell -ExecutionPolicy Bypass -File start-server.ps1
# Then open http://localhost:8000/ in your browser.  Press Ctrl+C to stop.

param(
    [int]$Port = 8000,
    [string]$Root = $PSScriptRoot
)

if (-not $Root) { $Root = (Get-Location).Path }

# Bind to BOTH loopback forms. Browsers often resolve "localhost" to IPv6 ::1,
# while an HttpListener prefix of "localhost" matches only the literal host
# "localhost" (not 127.0.0.1 or ::1) -> 400 Bad Request. Binding 127.0.0.1 and
# [::1] explicitly covers every address the browser may pick, and both register
# without administrator rights (unlike the "+" wildcard, which needs admin).
$displayUrl = "http://localhost:$Port/"

$listener = New-Object System.Net.HttpListener
$listener.Prefixes.Add("http://127.0.0.1:$Port/")
$listener.Prefixes.Add("http://[::1]:$Port/")

try {
    $listener.Start()
} catch {
    Write-Host "Could not start server on port $Port. Is it already in use? Try: -Port 8080" -ForegroundColor Red
    Write-Host "(If it was just stopped, wait a few seconds for the port to free up.)" -ForegroundColor Yellow
    Write-Host $_.Exception.Message
    exit 1
}

Write-Host ""
Write-Host "  NY Election Districts map server running" -ForegroundColor Green
Write-Host "  -> open  $displayUrl" -ForegroundColor Cyan
Write-Host "  Serving: $Root"
Write-Host "  Press Ctrl+C to stop."
Write-Host ""

$mime = @{
    ".html" = "text/html; charset=utf-8"
    ".js"   = "application/javascript; charset=utf-8"
    ".json" = "application/json; charset=utf-8"
    ".css"  = "text/css; charset=utf-8"
    ".geojson" = "application/json; charset=utf-8"
    ".png"  = "image/png"
    ".svg"  = "image/svg+xml"
}

while ($listener.IsListening) {
    try {
        $ctx = $listener.GetContext()
    } catch {
        break
    }
    $req = $ctx.Request
    $res = $ctx.Response
    try {
        $rel = [System.Uri]::UnescapeDataString($req.Url.AbsolutePath.TrimStart("/"))
        if ([string]::IsNullOrWhiteSpace($rel)) { $rel = "index.html" }
        $path = Join-Path $Root $rel
        # prevent path traversal
        $full = [System.IO.Path]::GetFullPath($path)
        if (-not $full.StartsWith([System.IO.Path]::GetFullPath($Root))) {
            $res.StatusCode = 403; $res.Close(); continue
        }
        if (Test-Path $full -PathType Leaf) {
            $ext = [System.IO.Path]::GetExtension($full).ToLower()
            $res.ContentType = if ($mime.ContainsKey($ext)) { $mime[$ext] } else { "application/octet-stream" }
            $bytes = [System.IO.File]::ReadAllBytes($full)
            $res.ContentLength64 = $bytes.Length
            $res.OutputStream.Write($bytes, 0, $bytes.Length)
            Write-Host ("  200  {0}" -f $rel)
        } else {
            $res.StatusCode = 404
            $msg = [System.Text.Encoding]::UTF8.GetBytes("404 Not Found: $rel")
            $res.OutputStream.Write($msg, 0, $msg.Length)
            Write-Host ("  404  {0}" -f $rel) -ForegroundColor Yellow
        }
    } catch {
        try { $res.StatusCode = 500 } catch {}
        Write-Host ("  500  {0}" -f $_.Exception.Message) -ForegroundColor Red
    } finally {
        $res.Close()
    }
}

$listener.Stop()

