
chcp 65001
set PYTHONIOENCODING=utf-8

pushd "hyposolus"
call "..\python\python.exe" "main.py" > "..\log.txt" 2>&1
popd
