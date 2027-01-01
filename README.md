# Baixar Música

App pessoal: cole o link de um vídeo/música e baixe o áudio em MP3 ou M4A.
Frontend é um PWA (publicável no GitHub Pages); o download é feito por um
backend Flask local rodando no Termux do próprio aparelho.

## Setup

### 1. Backend (Termux)
    pkg upgrade -y
    pkg install python ffmpeg git nodejs -y
    git clone https://github.com/captacaod2g-prog/baixar-musica
    cd baixar-musica
    pip install -r requirements.txt
    python server.py

Sobe em `http://localhost:5000`, acessível só pelo próprio aparelho.

### 2. Frontend (opção A — servido pelo backend)
Abra `http://localhost:5000` no navegador do celular.
Não precisa de configuração.

### 3. Frontend (opção B — GitHub Pages)
Publique a pasta raiz no GitHub Pages.
Abra o app no celular e vá em **Configurações** → backend URL →
`http://localhost:5000`.

## Uso
1. Cole um link no campo.
2. Escolha formato (MP3 320, 192, 128 ou M4A 256).
3. Toque em **Baixar**.
4. O arquivo vai para a pasta Downloads.

## Limitações
- Backend precisa estar rodando (Termux aberto).
- Só o áudio é baixado (não vídeo).
- Uso pessoal. Verifique se você tem direito ao conteúdo.
