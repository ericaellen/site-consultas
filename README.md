
## LINK DO VÍDEO DE APRESENTAÇÃO:
[Assistir à apresentação do projeto](https://youtu.be/bKpVcCInDME)


# Site-consultas

Sistema web para gerenciamento de pessoas, médicos, especialidades, consultas e prontuários.

## Informações acadêmicas

- Dupla: Érica Ellen Araújo de Barros e Maise Santana dos Santos
- Turma: 4ADS
- Disciplina: Web I
- Professor: Carlos Anderson
- Data inicial: 08/10/2026

## Funcionalidades

- CRUD de pessoas.
- CRUD de médicos e associação com especialidades.
- CRUD de especialidades.
- CRUD de consultas, vinculando pessoa e médico.
- CRUD de prontuários.
- Login e controle de acesso por grupos.
- Telas de detalhe com relacionamentos entre os registros.

## Tecnologias

- Python 3.12
- Django 6.1
- SQLite
- HTML, CSS e JavaScript

## Instalação

Execute os comandos a partir da raiz do repositório.

### Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Windows

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Se o PowerShell bloquear a ativação, execute `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` e tente novamente.

## Preparação do banco de dados

Acesse a pasta do projeto Django e aplique todas as migrations:

```bash
cd site_consultas
python manage.py migrate
```

Na raiz do repositório, o mesmo comando pode ser executado assim:

```bash
python site_consultas/manage.py migrate
```

Depois, configure os grupos e suas permissões:

```bash
cd site_consultas
python manage.py criar_grupos
```

Os grupos criados são:

- `Recepção`: gerencia pessoas e consultas; possui acesso de visualização a médicos e especialidades.
- `Médicos`: visualiza pessoas, médicos, especialidades e consultas; gerencia prontuários.

## Dados de teste

O arquivo `site_consultas/pessoa/fixtures/dados_teste.json` contém pessoas, médicos, especialidades, consultas e prontuários fictícios. Ele não contém contas de autenticação.

Carregue os dados apenas em um banco de desenvolvimento vazio ou faça backup antes, pois a fixture usa chaves primárias fixas e pode haver conflito com registros existentes:

```bash
cd site_consultas
python manage.py loaddata pessoa/fixtures/dados_teste.json
```

Na raiz do repositório, use:

```bash
python site_consultas/manage.py loaddata site_consultas/pessoa/fixtures/dados_teste.json
```

## Usuários de teste

A fixture não cria usuários nem senhas. Após carregar os dados e configurar os grupos, execute:

```bash
cd site_consultas
python manage.py criar_usuarios
```

Esse comando cria contas para médicos e recepcionistas cadastrados que ainda não tenham usuário vinculado. O login usa o CPF da Pessoa cadastrada. Todos recebem a senha:

```text
senha1234
```

Os médicos da fixture são vinculados às pessoas `Marina Duarte` e `Paulo Nunes`. Quando o comando cria as contas, o login usa o CPF cadastrado para cada Pessoa:

| Perfil | CPF de acesso | Senha |
|---|---|---|
| Médico | CPF cadastrado em `Marina Duarte` | `senha1234` |
| Médico | CPF cadastrado em `Paulo Nunes` | `senha1234` |

A disponibilidade dessas contas depende da execução do comando `criar_usuarios` e da carga da fixture. Não há recepcionista ou usuário administrador na fixture.

### Criar o administrador pelo terminal

Acesse a pasta do projeto Django e execute:

```bash
cd site_consultas
python manage.py createsuperuser
```

No terminal, informe:

- Usuário: `admin`
- E-mail: opcional
- Senha: `senha1234`
- Confirmação da senha: `senha1234`

O usuário deve ser exatamente `admin` para manter a compatibilidade com os dois acessos do sistema:

| Acesso | Identificador | Senha |
|---|---|---|
| Interface | CPF `000.000.000-00` ou `00000000000` | `senha1234` |
| Django Admin | Usuário `admin` | `senha1234` |

Acesse a administração em `http://127.0.0.1:8000/admin/` usando usuário `admin` e senha `senha1234`. A senha pode ser alterada posteriormente pelo próprio Django Admin.

## Executar o projeto

Com o ambiente virtual ativado e dentro da pasta `site_consultas`:

```bash
python manage.py runserver
```

Acesse:

- Aplicação: http://127.0.0.1:8000/
- Administração Django: http://127.0.0.1:8000/admin/

Para encerrar o servidor, pressione `Ctrl+C`.

## Divisão das responsabilidades

### Recepção

- Cadastrar, consultar, editar e excluir pessoas.
- Consultar médicos e especialidades.
- Cadastrar, consultar, editar e excluir consultas.

### Médicos

- Consultar pessoas, médicos e especialidades.
- Consultar consultas destinadas ao sistema.
- Cadastrar, consultar, editar e excluir prontuários.

Os usuários vinculados a recepcionistas ou médicos recebem automaticamente o grupo correspondente ao salvar o cadastro.

## Testes

Na pasta `site_consultas`, execute:

```bash
python manage.py test
```

## Créditos do template

A interface utiliza o template visual **Dr PRO**, adaptado e integrado ao Django. Mantêm-se os créditos e licenças dos recursos inclusos, como Bootstrap, Owl Carousel, jQuery UI, jQuery, Font Awesome, GreenSock, Parallax e demais bibliotecas presentes na pasta `static/plugins`.

## Licença

Consulte o arquivo `LICENSE` para as informações de licença deste projeto.
