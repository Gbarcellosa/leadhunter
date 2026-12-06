# LeadHunter

Aplicação desktop/local em Python para pesquisa de empresas por região e organização de contatos em um fluxo simples de prospecção.

> Projeto de automação e organização de dados. Não é uma ferramenta de monitoramento ou detecção de ameaças.

## Funcionalidades

- Pesquisa por tipo de negócio, cidade, bairro, raio e quantidade máxima.
- Consulta a dados públicos do OpenStreetMap por meio de Nominatim e Overpass API.
- Organização de empresas e contatos em um CRM local.
- Acompanhamento de status e observações dos registros.
- Dashboard de prospecção.
- Exportação de dados para Excel.
- Persistência local com SQLite.

## Tecnologias

- Python
- SQLite
- APIs HTTP / JSON
- OpenStreetMap: Nominatim e Overpass API
- HTML, CSS e JavaScript no frontend
- PyInstaller para empacotamento no Windows

## Competências demonstradas

- Integração com APIs externas.
- Tratamento e organização de dados.
- Persistência local com banco relacional.
- Automação de tarefas repetitivas.
- Separação entre interface, lógica da aplicação e armazenamento.
- Testes automatizados para componentes do projeto.

Essas competências são transferíveis para rotinas de automação e suporte a operações de TI. O projeto não implementa funções de segurança cibernética.

## Requisitos

- Python 3.12 (versão recomendada para execução e testes).
- Node.js 18 ou superior para os testes do frontend.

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

Execute os testes no ambiente local antes de publicar alterações.

## Build para Windows

Execute `build.bat`. O script instala o PyInstaller e gera o executável. Para criar também o instalador, instale o Inno Setup 6.

## Dados e uso responsável

- As consultas utilizam serviços públicos do OpenStreetMap.
- Respeite as políticas de uso e limites de Nominatim e Overpass API.
- Evite consultas em alta frequência e implemente intervalos adequados.
- O banco local pode conter dados de contatos comerciais; proteja o arquivo e não publique bases reais.
- O banco SQLite local está excluído do Git pelo `.gitignore`. Faça cópias de segurança conforme necessário.
- Não utilize os dados para fins incompatíveis com as condições dos provedores ou com a legislação aplicável.

## Limitações conhecidas

O projeto ainda possui bugs e pontos a melhorar. A aplicação deve ser considerada em desenvolvimento, e não um produto pronto para uso crítico. Verifique o comportamento no seu ambiente e reporte problemas por meio das Issues do repositório.

## Próximas melhorias possíveis

- Melhorar validações e tratamento de erros de API.
- Adicionar logs estruturados para facilitar diagnóstico.
- Fortalecer testes de integração e cobertura de casos extremos.
- Melhorar documentação de instalação e recuperação de dados.
- Revisar privacidade e retenção dos dados locais.
