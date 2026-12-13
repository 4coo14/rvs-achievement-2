# Ачивка № 2 по РВС

Высокий уровень. Браузер отправляет `POST /increment` с целым числом от 0 до 100. При успехе система сохраняет входное `n` в PostgreSQL и возвращает `n + 1`.

Браузер → Nginx (`8080`) → Flask через Waitress (`8000`) → PostgreSQL (`5432`).

## Ход работы

1. Подготовил две UML-диаграммы — компоненты и последовательность запроса в трёх сценариях. [Открыть файл PDF](https://github.com/4coo14/rvs-achievement-2/blob/main/Diagrams.%20Achievement%20%232.pdf)
2. Реализовал маршрут `POST /increment` и функцию `process_number`. В одной транзакции она проверяет `n` и `n + 1`, сохраняет принятое число или передаёт ошибку обработчику. Обработчик пишет причину в лог и возвращает `409`. [Код приложения](app.py)
3. Настроил Nginx на передачу запросов во Flask и добавил браузерную форму для проверки. [Конфигурация Nginx](nginx.conf)

## Запуск на Windows

Понадобятся Python 3.13, PostgreSQL 17 с **Command Line Tools** и распакованный Nginx для Windows. Команды выполняются в PowerShell из папки проекта.

[Python для Windows](https://www.python.org/downloads/windows/) · [PostgreSQL для Windows](https://www.postgresql.org/download/windows/) · [Nginx для Windows](https://nginx.org/en/docs/windows.html)

### 1. Установить зависимости

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\requirements.txt
```

### 2. Создать базу и таблицу

В первом окне PowerShell введи пароль пользователя `postgres` в появившемся диалоге. Команду `createdb.exe` выполни один раз при создании базы.

```powershell
$pgBin = "$env:ProgramFiles\PostgreSQL\17\bin"
$env:PGHOST = '127.0.0.1'
$env:PGPORT = '5432'
$env:PGUSER = 'postgres'
$cred = Get-Credential -UserName 'postgres' -Message 'Пароль PostgreSQL'
$env:PGPASSWORD = $cred.GetNetworkCredential().Password
& "$pgBin\createdb.exe" --maintenance-db=postgres achievement2
$env:PGDATABASE = 'achievement2'
& "$pgBin\psql.exe" -v ON_ERROR_STOP=1 -f .\schema.sql
```

### 3. Запустить приложение и прокси

В том же окне с параметрами PostgreSQL запусти Flask через Waitress.

```powershell
.\.venv\Scripts\waitress-serve.exe --listen=127.0.0.1:8000 app:app
```

Открой второе окно PowerShell в папке проекта. В первой строке укажи свой путь к `nginx.exe`.

```powershell
$nginxExe = 'C:\tools\nginx\nginx.exe'
$nginxPrefix = (Get-Location).Path.Replace('\', '/') + '/'
$nginxConfig = $nginxPrefix + 'nginx.conf'
New-Item -ItemType Directory -Force -Path .\logs,.\temp | Out-Null
& $nginxExe -p $nginxPrefix -c $nginxConfig -t
if ($LASTEXITCODE -eq 0) {
    & $nginxExe -p $nginxPrefix -c $nginxConfig
}
```

### 4. Проверить через браузер

Открой форму и отправь эти числа по порядку на пустой таблице. [Форма проверки](http://127.0.0.1:8080/)

| Число | Код HTTP | Ожидаемый результат |
| --- | --- | --- |
| `100` | `200` | `{"result": 101}` |
| `100` повторно | `409` | «Число уже поступало» |
| `99` | `409` | «Уже обработано число на единицу больше» |

Обе причины `409` должны появиться в окне Flask. После трёх запросов в таблице должна остаться одна строка со значением `100`. Чтобы посмотреть её, останови Flask через **Ctrl+C** и выполни команду в том же окне.

```powershell
& "$pgBin\psql.exe" -c 'SELECT n FROM processed_numbers ORDER BY n;'
```

Чтобы остановить Nginx, выполни команду во втором окне.

```powershell
& $nginxExe -p $nginxPrefix -c $nginxConfig -s quit
```

[Репозиторий, использованный как образец оформления](https://github.com/raibee/rvs-achievement-2)
