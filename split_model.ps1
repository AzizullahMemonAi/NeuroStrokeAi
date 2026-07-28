$path = "models\stroke_model.zip"
$partSize = 90000000 # 90MB
$fileStream = [System.IO.File]::OpenRead($path)
$buffer = New-Object byte[] $partSize
$partNumber = 1

while ($fileStream.Position -lt $fileStream.Length) {
    $bytesRead = $fileStream.Read($buffer, 0, $partSize)
    $partName = "{0:D2}" -f $partNumber
    $partPath = "$path.part-$partName"
    $outStream = [System.IO.File]::Create($partPath)
    $outStream.Write($buffer, 0, $bytesRead)
    $outStream.Close()
    Write-Host "Created $partPath"
    $partNumber++
}
$fileStream.Close()
Write-Host "Done splitting."
