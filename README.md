# Site-consultas

*Nome: Érica Ellen Araújo de Barros*
*Turma: 4ADS*
*Disciplina: Web I*
*Prof.: Carlos Anderson*

Data: 08/10/2026
Meu projeto será um sistema web de consultas médicas.
Realizei para a atividade de hoje:
- Implementei o CRUD completo de pessoas;
- Implementei o CRUD completo de médicos, incluindo a seleção de especialidades;
- Implementei o CRUD completo de especialidades;
- Implementei o CRUD completo de consultas, vinculando cada consulta a uma pessoa e a um médico;
- Nas telas de detalhe, exibo as informações completas dos registros e seus relacionamentos.

## Carregar dados de teste

O arquivo `site_consultas/pessoa/fixtures/dados_teste.json` contém dados fictícios
de pessoas, médicos, especialidades, consultas e prontuários. Ele também inclui
as relações entre médicos e especialidades. Não contém usuários nem senhas.

Na raiz do repositório, com o ambiente virtual ativado, execute:

```powershell
python .\site_consultas\manage.py migrate
python .\site_consultas\manage.py loaddata site_consultas\pessoa\fixtures\dados_teste.json
```

Carregue a fixture em um banco de desenvolvimento vazio ou faça backup antes:
ela usa chaves primárias fixas e pode conflitar com registros já existentes.