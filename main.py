import random
import string
import os
import re  # Adicionado para validações eficientes
from PIL import Image, ImageDraw, ImageFont

# =========================
# CONFIGURAÇÕES DE CAMINHO
# =========================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PASTA_IMAGENS = os.path.join(BASE_DIR, "imagens_placas")
PASTA_TEMPLATES = os.path.join(PASTA_IMAGENS, "templates")
PASTA_FONTES = os.path.join(BASE_DIR, "fontes")

os.makedirs(PASTA_TEMPLATES, exist_ok=True)

TEMPLATE_ANTIGO = os.path.join(PASTA_TEMPLATES, "template_antigo.png")
TEMPLATE_MERCOSUL = os.path.join(PASTA_TEMPLATES, "template_mercosul.png")
ARQUIVO_TXT = os.path.join(BASE_DIR, "placas.txt")
FONTE_ANTIGA = os.path.join(PASTA_FONTES, "CharlesWright-Bold.otf")
FONTE_MERCOSUL = os.path.join(PASTA_FONTES, "FE.TTF")

TAMANHO_FONTE = 150

# =========================
# VALIDAÇÕES E AUXILIARES
# =========================
def verificar_arquivos():
    """Garante que os arquivos dependentes existem antes de rodar a aplicação."""
    for caminho in [FONTE_ANTIGA, FONTE_MERCOSUL, TEMPLATE_ANTIGO, TEMPLATE_MERCOSUL]:
        if not os.path.exists(caminho):
            raise FileNotFoundError(f"Arquivo essencial não encontrado: {caminho}")

def validar_e_formatar_insercao(texto, tipo):
    """Utiliza Regex para validar estritamente o padrão das placas brasileiras."""
    texto = texto.upper().replace("-", "").strip()
    
    if tipo == "antigo":
        # Verifica se obedece estritamente 3 letras e 4 números
        if re.match(r"^[A-Z]{3}[0-9]{4}$", texto):
            return f"{texto[:3]}-{texto[3:]}"
    elif tipo == "mercosul":
        # Verifica se obedece LLLNLNN
        if re.match(r"^[A-Z]{3}[0-9][A-Z][0-9]{2}$", texto):
            return texto
            
    return None

# =========================
# GERADORES AUTOMÁTICOS
# =========================
def gerar_placa_antiga():
    letras = ''.join(random.choices(string.ascii_uppercase, k=3))
    numeros = ''.join(random.choices(string.digits, k=4))
    return f"{letras}-{numeros}"

def gerar_placa_mercosul():
    letras_ini = ''.join(random.choices(string.ascii_uppercase, k=3))
    num1 = random.choice(string.digits)
    letra2 = random.choice(string.ascii_uppercase)
    num2 = ''.join(random.choices(string.digits, k=2))
    return f"{letras_ini}{num1}{letra2}{num2}"

# =========================
# PROCESSAMENTO DE IMAGEM
# =========================
def desenhar_texto(draw, texto, fonte, img_w, img_h, offset_y, espaco):
    y = img_h // 2 + offset_y

    total_w = 0
    for char in texto:
        bbox = draw.textbbox((0, 0), char, font=fonte)
        total_w += (bbox[2] - bbox[0]) + espaco
    total_w -= espaco

    x = (img_w - total_w) // 2

    for char in texto:
        bbox = draw.textbbox((0, 0), char, font=fonte)
        w = bbox[2] - bbox[0]

        # Sombra projetada (Melhora detecção de contraste do ALPR)
        draw.text((x+2, y+2), char, font=fonte, fill=(50, 50, 50))
        draw.text((x, y), char, font=fonte, fill=(0, 0, 0))

        x += w + espaco

def criar_imagem_placa(texto, tipo):
    if tipo == "antigo":
        img = Image.open(TEMPLATE_ANTIGO).convert("RGB")
        fonte = ImageFont.truetype(FONTE_ANTIGA, TAMANHO_FONTE)
        offset_y, espaco = -10, 15
    else:
        img = Image.open(TEMPLATE_MERCOSUL).convert("RGB")
        fonte = ImageFont.truetype(FONTE_MERCOSUL, TAMANHO_FONTE)
        offset_y, espaco = -50, 25

    draw = ImageDraw.Draw(img)
    largura, altura = img.size
    desenhar_texto(draw, texto, fonte, largura, altura, offset_y, espaco)
    return img

# =========================
# FLUXO PRINCIPAL DA INTERFACE
# =========================
def main():
    verificar_arquivos()
    
    print("\n" + "="*45)
    print("     GERADOR DE PLACAS VEICULARES (ALPR)    ")
    print("="*45)

    while True:
        tipo_placa = input("➔ Tipo de placa (antigo / mercosul): ").strip().lower()
        if tipo_placa in ["antigo", "mercosul"]:
            break
        print("❌ Opção inválida! Digite 'antigo' ou 'mercosul'.")

    while True:
        acao = input("➔ Deseja inserir ou gerar a placa? (inserir / gerar): ").strip().lower()
        if acao in ["inserir", "gerar"]:
            break
        print("❌ Opção inválida! Digite 'inserir' ou 'gerar'.")

    quantidade = 1
    if acao == "gerar":
        print("-" * 45)
        while True:
            try:
                quantidade = int(input("➔ Quantidade de placas a gerar: "))
                if quantidade > 0:
                    break
                print("❌ Por favor, insira um número maior que zero.")
            except ValueError:
                print("❌ Entrada inválida! Digite um número inteiro válido.")

    placas = set()
    print("-" * 45)

    if acao == "inserir":
        mascara = "LLLNNNN" if tipo_placa == "antigo" else "LLLNLNN"
        while len(placas) < quantidade:
            entrada = input(f"➔ Digite os caracteres da placa ({mascara}): ")
            placa_validada = validar_e_formatar_insercao(entrada, tipo_placa)
            
            if placa_validada:
                # Evita duplicar na pasta local
                placa_limpa = placa_validada.replace("-", "")
                caminho_teste = os.path.join(PASTA_IMAGENS, f"placa_{placa_limpa}.png")
                if os.path.exists(caminho_teste):
                    print("⚠️ Esta placa já existe na pasta de imagens. Digite outra.")
                    continue
                placas.add(placa_validada)
            else:
                print(f"❌ Formato inválido! Siga o padrão da máscara ({mascara}).")
    else:
        # Geração automática tratando colisões com arquivos físicos existentes
        print("🎲 Gerando combinações únicas...")
        while len(placas) < quantidade:
            placa = gerar_placa_antiga() if tipo_placa == "antigo" else gerar_placa_mercosul()
            placa_limpa = placa.replace("-", "")
            caminho_teste = os.path.join(PASTA_IMAGENS, f"placa_{placa_limpa}.png")
            
            # Só adiciona se não existir no set atual nem no diretório
            if not os.path.exists(caminho_teste):
                placas.add(placa)

    # Gravação no Histórico TXT
    with open(ARQUIVO_TXT, "a", encoding="utf-8") as f:
        for p in placas:
            f.write(f"[{tipo_placa.upper()}] {p}\n")

    # Renderização Física das Imagens
    print("-" * 45)
    print("⚙️  Processando e renderizando imagens...")

    for placa in placas:
        placa_limpa = placa.replace("-", "")
        img = criar_imagem_placa(placa, tipo_placa)
        caminho = os.path.join(PASTA_IMAGENS, f"placa_{placa_limpa}.png")
        img.save(caminho)

    print("="*45)
    print(f"✅ Sucesso! {len(placas)} placa(s) [{tipo_placa.upper()}] processada(s).")
    print("="*45 + "\n")

if __name__ == "__main__":
    main()