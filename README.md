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

## Regras de negócio e usuários

### Cadastro de perfis

- Uma Pessoa cadastrada pode ser vinculada a Médico ou Recepcionista.
- O cadastro de Médico solicita Pessoa existente e CRM; os dados pessoais não são repetidos.
- O cadastro de Recepcionista solicita apenas uma Pessoa existente.
- Ao vincular o perfil, o sistema cria a conta de usuário usando o CPF da Pessoa, com senha inicial `senha1234`.
- Médicos recebem o grupo `Médicos`; recepcionistas recebem o grupo `Recepção`.

### Login

- Médicos e recepcionistas entram pela interface usando o CPF cadastrado, com ou sem pontuação.
- Login por nome de usuário não é aceito na interface.
- Todos os usuários criados pelo sistema começam com a senha `senha1234`.
- Usuários podem alterar suas próprias senhas no Django Admin, quando permitidos pelo sistema.
- O administrador pode continuar alterando senhas no Django Admin.

### Administrador

O administrador possui acesso aos dois tipos de login:

| Acesso | Usuário ou CPF | Senha |
|---|---|---|
| Django Admin | `admin` | `senha1234` |
| Interface do sistema | `000.000.000-00` ou `00000000000` | `senha1234` |

Crie o administrador pelo terminal com usuário exatamente `admin`:

```bash
cd site_consultas
python manage.py createsuperuser
```

Informe:

- Usuário: `admin`
- E-mail: opcional
- Senha: `senha1234`

O usuário `admin` deve ser mantido como superusuário com esse nome. Essa regra permite que o mesmo administrador acesse `/admin/` pelo usuário `admin` e a interface pelo CPF `00000000000`.

Depois da configuração, execute:

```bash
python manage.py criar_grupos
python manage.py criar_usuarios
```

A fixture não cria usuários nem senhas. Os usuários gerados pelo comando `criar_usuarios` têm o CPF como login.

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

- Gerencia pessoas e consultas.
- Visualiza médicos, especialidades e recepcionistas separadamente.
- Não cria, edita ou exclui médicos ou recepcionistas.

### Médicos

- Visualiza pessoas, médicos, especialidades e consultas.
- Gerencia prontuários.

### Administrador

- Gerencia usuários e permissões pelo Django Admin.
- Pode alterar a senha de qualquer usuário.

## Testes

Na pasta `site_consultas`, execute:

```bash
python manage.py test
```

## Créditos do template

A interface utiliza o template visual **Dr PRO**, adaptado e integrado ao Django. Mantêm-se os créditos e licenças dos recursos inclusos, como Bootstrap, Owl Carousel, jQuery UI, jQuery, Font Awesome, GreenSock, Parallax e demais bibliotecas presentes na pasta `static/plugins`.

## Licença

Consulte o arquivo `LICENSE` para as informações de licença deste projeto.