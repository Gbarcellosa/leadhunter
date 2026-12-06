# LeadHunter

Aplicativo local para buscar empresas por região usando dados do OpenStreetMap e organizar leads em um CRM simples.

## Recursos

- Busca por tipo de negócio, cidade, bairro, raio e quantidade máxima.
- Cadastro e acompanhamento de leads, com status e observações.
- Dashboard de prospecção.
- Exportação dos leads para Excel.
- Banco SQLite local.

## Requisitos

- Python 3.12 (recomendado; versão usada nos testes).
- Node.js 18 ou superior para executar os testes do frontend.

## Executar em desenvolvimento

No PowerShell, na pasta do projeto:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
.\.venv\Scripts\python.exe launcher.py
```

O launcher abre o navegador em `http://localhost:8001`. Na execução pelo código-fonte, o banco fica em `backend\leadhunter.db`.

## Testes

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s backend\tests -v
node --test frontend\tests\app.test.js
```

## Build para Windows

Execute `build.bat`. O script instala o PyInstaller e gera o executável. Para criar também o instalador, instale o Inno Setup 6.

## Dados

As buscas consultam os serviços públicos do OpenStreetMap. Verifique as políticas de uso do Nominatim e do Overpass API antes de aumentar a frequência de consultas. O banco contém dados locais dos leads e está excluído do Git pelo `.gitignore`; faça cópias de segurança conforme necessário.

## Tem bugs
Raziada o programa apresenta alguns bugs e erros e esta disponível ai para quem quiser usar.
