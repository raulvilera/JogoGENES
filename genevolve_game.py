import pygame
import sys
import math
import random
from pygame.locals import *

# Inicialização do Pygame
pygame.init()
pygame.font.init()

# Configurações da tela
WIDTH, HEIGHT = 1000, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("GenEvolve: A Jornada Genética")

# Cores
BACKGROUND = (10, 30, 50)
PANEL_BG = (20, 50, 80, 200)
TEXT_COLOR = (220, 240, 255)
ACCENT = (0, 200, 150)
ACCENT2 = (255, 150, 50)
CELL_COLOR = (150, 200, 255)
DNA_COLOR = (50, 200, 100)

# Fontes
title_font = pygame.font.SysFont("arial", 48, bold=True)
heading_font = pygame.font.SysFont("arial", 32, bold=True)
normal_font = pygame.font.SysFont("arial", 24)
small_font = pygame.font.SysFont("arial", 18)

class Button:
    def __init__(self, x, y, width, height, text, color=ACCENT, hover_color=(0, 230, 180)):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.is_hovered = False
        
    def draw(self, surface):
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(surface, color, self.rect, border_radius=12)
        pygame.draw.rect(surface, (255, 255, 255), self.rect, 2, border_radius=12)
        
        text_surf = normal_font.render(self.text, True, (20, 20, 30))
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
        
    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)
        
    def is_clicked(self, pos, event):
        if event.type == MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(pos)
        return False

class DNAStrand:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.segments = []
        self.length = 100
        self.angle = random.uniform(0, math.pi*2)
        self.speed = 0.05
        self.radius = 8
        
        # Criar segmentos do DNA
        for i in range(20):
            self.segments.append((x, y - i * 10))
            
    def update(self):
        # Movimento suave
        self.angle += self.speed
        dx = math.sin(self.angle) * 0.5
        dy = math.cos(self.angle) * 0.5
        
        # Atualizar segmentos
        new_segments = []
        new_segments.append((self.segments[0][0] + dx, self.segments[0][1] + dy))
        
        for i in range(1, len(self.segments)):
            px, py = new_segments[i-1]
            sx, sy = self.segments[i]
            
            # Calcular direção para o segmento anterior
            dx = px - sx
            dy = py - sy
            dist = math.sqrt(dx*dx + dy*dy)
            
            if dist > 10:  # Comprimento do segmento
                dx, dy = dx/dist, dy/dist
                new_segments.append((sx + dx*2, sy + dy*2))
            else:
                new_segments.append((sx, sy))
                
        self.segments = new_segments
        
    def draw(self, surface):
        for i, (x, y) in enumerate(self.segments):
            color = DNA_COLOR if i % 2 == 0 else (200, 100, 200)
            pygame.draw.circle(surface, color, (int(x), int(y)), self.radius)
            
            if i > 0:
                prev_x, prev_y = self.segments[i-1]
                pygame.draw.line(surface, (200, 220, 255), (prev_x, prev_y), (x, y), 3)

class Cell:
    def __init__(self, x, y, size):
        self.x = x
        self.y = y
        self.size = size
        self.pulse = 0
        self.pulse_speed = 0.05
        self.nucleus = []
        self.dna_strands = []
        
        # Criar núcleo
        for _ in range(5):
            angle = random.uniform(0, math.pi*2)
            distance = random.uniform(5, size*0.3)
            nx = x + math.cos(angle) * distance
            ny = y + math.sin(angle) * distance
            self.nucleus.append((nx, ny, random.uniform(3, 8)))
            
        # Criar fitas de DNA
        for _ in range(3):
            angle = random.uniform(0, math.pi*2)
            distance = random.uniform(10, size*0.4)
            dx = x + math.cos(angle) * distance
            dy = y + math.sin(angle) * distance
            self.dna_strands.append(DNAStrand(dx, dy))
        
    def update(self):
        self.pulse += self.pulse_speed
        for strand in self.dna_strands:
            strand.update()
        
    def draw(self, surface):
        # Membrana celular
        pulse_offset = math.sin(self.pulse) * 3
        current_size = self.size + pulse_offset
        
        pygame.draw.circle(surface, CELL_COLOR, (self.x, self.y), current_size)
        pygame.draw.circle(surface, (100, 150, 220), (self.x, self.y), current_size, 3)
        
        # Núcleo
        for x, y, r in self.nucleus:
            pygame.draw.circle(surface, (180, 100, 180), (int(x), int(y)), int(r))
            
        # DNA
        for strand in self.dna_strands:
            strand.draw(surface)

class Game:
    def __init__(self):
        self.clock = pygame.time.Clock()
        self.running = True
        self.current_screen = "menu"
        self.score = 0
        self.total_score = 0
        self.cells = []
        self.dna_strands = []
        self.buttons = []
        self.topics = [
            "Hereditariedade",
            "Mitose e Meiose",
            "Leis de Mendel",
            "Heredograma",
            "Codominância",
            "Adaptação",
            "Especiação",
            "Evolução"
        ]
        self.current_topic = 0
        self.init_objects()
        
    def init_objects(self):
        # Criar células
        for _ in range(5):
            x = random.randint(100, WIDTH-100)
            y = random.randint(100, HEIGHT-100)
            size = random.randint(30, 60)
            self.cells.append(Cell(x, y, size))
            
        # Criar fitas de DNA flutuantes
        for _ in range(10):
            x = random.randint(0, WIDTH)
            y = random.randint(0, HEIGHT)
            self.dna_strands.append(DNAStrand(x, y))
            
        # Criar botões
        self.buttons = [
            Button(WIDTH//2 - 150, HEIGHT//2, 300, 60, "INICIAR MISSÃO CIENTÍFICA"),
            Button(WIDTH//2 - 150, HEIGHT//2 + 100, 300, 60, "VISUALIZAR RELATÓRIO", ACCENT2),
            Button(WIDTH//2 - 150, HEIGHT//2 + 200, 300, 60, "SAIR", (200, 80, 80))
        ]
        
        self.topic_buttons = []
        for i in range(len(self.topics)):
            x = 150 + (i % 3) * 250
            y = 200 + (i // 3) * 80
            self.topic_buttons.append(Button(x, y, 220, 50, self.topics[i]))
        
    def draw_menu(self):
        # Fundo animado
        screen.fill(BACKGROUND)
        
        # Desenhar células e DNA
        for cell in self.cells:
            cell.draw(screen)
        for strand in self.dna_strands:
            strand.draw(screen)
            
        # Camada de sobreposição
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((10, 30, 50, 200))
        screen.blit(overlay, (0, 0))
        
        # Título
        title = title_font.render("GENEVOLVE", True, (0, 220, 180))
        subtitle = heading_font.render("A Jornada Genética", True, (200, 220, 255))
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 100))
        screen.blit(subtitle, (WIDTH//2 - subtitle.get_width()//2, 170))
        
        # Botões
        for button in self.buttons:
            button.draw(screen)
            
        # Créditos
        credit = small_font.render("Desenvolvido para o Ensino de Biologia - BNCC 9º Ano", True, (150, 180, 200))
        screen.blit(credit, (WIDTH//2 - credit.get_width()//2, HEIGHT - 50))
        
    def draw_topic_selection(self):
        # Fundo animado
        screen.fill(BACKGROUND)
        for strand in self.dna_strands:
            strand.draw(screen)
            
        # Título
        title = heading_font.render("SELECIONE UM TÓPICO PARA ESTUDAR", True, ACCENT)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 80))
        
        # Instruções
        instruction = normal_font.render("Complete todos os tópicos para dominar a genética e evolução!", True, TEXT_COLOR)
        screen.blit(instruction, (WIDTH//2 - instruction.get_width()//2, 130))
        
        # Botões de tópicos
        for button in self.topic_buttons:
            button.draw(screen)
            
        # Voltar
        pygame.draw.rect(screen, (80, 80, 180), (20, 20, 100, 40), border_radius=8)
        back_text = normal_font.render("Voltar", True, TEXT_COLOR)
        screen.blit(back_text, (35, 25))
        
    def draw_topic_screen(self):
        screen.fill((20, 40, 60))
        
        # Cabeçalho
        pygame.draw.rect(screen, PANEL_BG, (0, 0, WIDTH, 80))
        topic_title = heading_font.render(f"Tópico: {self.topics[self.current_topic]}", True, TEXT_COLOR)
        screen.blit(topic_title, (20, 20))
        
        # Conteúdo educacional
        content_y = 120
        
        if self.current_topic == 0:  # Hereditariedade
            text = [
                "HEREDITARIEDADE: Transmissão de características de pais para filhos.",
                "• Os genes são unidades de hereditariedade",
                "• Localizados nos cromossomos",
                "• Cada gene tem diferentes versões chamadas alelos"
            ]
            # Desenhar células em divisão
            for i, cell in enumerate(self.cells[:3]):
                cell.x = 150 + i * 300
                cell.y = 350
                cell.draw(screen)
            
        elif self.current_topic == 1:  # Mitose e Meiose
            text = [
                "MITOSE: Divisão celular para crescimento e reparo.",
                "• Produz duas células idênticas",
                "• Mantém o número de cromossomos",
                "",
                "MEIOSE: Divisão celular para formação de gametas.",
                "• Produz quatro células com metade dos cromossomos",
                "• Importante para reprodução sexuada"
            ]
            # Desenhar divisão celular
            pygame.draw.circle(screen, CELL_COLOR, (WIDTH//2, 350), 50)
            pygame.draw.circle(screen, CELL_COLOR, (WIDTH//2 - 70, 350), 30)
            pygame.draw.circle(screen, CELL_COLOR, (WIDTH//2 + 70, 350), 30)
            
        elif self.current_topic == 2:  # Leis de Mendel
            text = [
                "LEIS DE MENDEL: Fundamentos da genética clássica",
                "",
                "1ª Lei (Segregação dos Fatores):",
                "• Cada organismo possui dois alelos para cada característica",
                "• Estes alelos se separam na formação dos gametas",
                "",
                "2ª Lei (Distribuição Independente):",
                "• Alelos para diferentes características segregam-se independentemente"
            ]
            # Desenhar quadro de Punnett
            pygame.draw.rect(screen, (100, 100, 150), (WIDTH//2 - 150, 300, 300, 200), 2)
            for i in range(1, 3):
                pygame.draw.line(screen, (100, 100, 150), (WIDTH//2 - 150 + i*100, 300), (WIDTH//2 - 150 + i*100, 500), 2)
                pygame.draw.line(screen, (100, 100, 150), (WIDTH//2 - 150, 300 + i*100), (WIDTH//2 + 150, 300 + i*100), 2)
                
        elif self.current_topic == 3:  # Heredograma
            text = [
                "HEREDOGRAMA: Representação gráfica da herança genética",
                "• Mostra relações familiares e transmissão de características",
                "• Símbolos padronizados:",
                "  ○ Quadrado = homem, Círculo = mulher",
                "  ○ Preenchido = afetado, Vazio = não afetado"
            ]
            # Desenhar heredograma simples
            pygame.draw.circle(screen, TEXT_COLOR, (WIDTH//2 - 100, 350), 20)
            pygame.draw.circle(screen, (200, 50, 50), (WIDTH//2, 350), 20)
            pygame.draw.rect(screen, TEXT_COLOR, (WIDTH//2 + 100, 330, 40, 40))
            
            pygame.draw.line(screen, TEXT_COLOR, (WIDTH//2 - 80, 350), (WIDTH//2 - 20, 350), 2)
            pygame.draw.line(screen, TEXT_COLOR, (WIDTH//2 + 20, 350), (WIDTH//2 + 80, 350), 2)
            pygame.draw.line(screen, TEXT_COLOR, (WIDTH//2, 370), (WIDTH//2, 420), 2)
            pygame.draw.circle(screen, TEXT_COLOR, (WIDTH//2 - 30, 450), 15)
            pygame.draw.circle(screen, TEXT_COLOR, (WIDTH//2 + 30, 450), 15)
            pygame.draw.line(screen, TEXT_COLOR, (WIDTH//2 - 30, 450), (WIDTH//2 + 30, 450), 2)
            
        elif self.current_topic == 4:  # Codominância
            text = [
                "DOMINÂNCIA INCOMPLETA E CODOMINÂNCIA",
                "",
                "DOMINÂNCIA INCOMPLETA:",
                "• Heterozigoto exibe fenótipo intermediário",
                "• Ex: Flores vermelhas (VV) + brancas (vv) = rosas (Vv)",
                "",
                "CODOMINÂNCIA:",
                "• Ambos os alelos se expressam completamente",
                "• Ex: Tipo sanguíneo AB"
            ]
            # Desenhar exemplo de flores
            pygame.draw.circle(screen, (220, 50, 50), (WIDTH//2 - 150, 400), 30)  # Vermelha
            pygame.draw.circle(screen, (255, 150, 180), (WIDTH//2, 400), 30)      # Rosa
            pygame.draw.circle(screen, (230, 230, 250), (WIDTH//2 + 150, 400), 30) # Branca
            
        elif self.current_topic == 5:  # Adaptação
            text = [
                "ADAPTAÇÃO: Características que melhoram a sobrevivência",
                "• Resultado da seleção natural",
                "• Exemplos:",
                "  ○ Camuflagem em animais",
                "  ○ Resistência a doenças em plantas",
                "  ○ Bicos de aves adaptados ao alimento"
            ]
            # Desenhar exemplo de adaptação
            pygame.draw.ellipse(screen, (100, 150, 100), (WIDTH//2 - 100, 350, 200, 80))  # Folha
            
        elif self.current_topic == 6:  # Especiação
            text = [
                "ESPECIAÇÃO: Formação de novas espécies",
                "• Ocorre quando populações ficam isoladas",
                "• Tipos de isolamento:",
                "  ○ Geográfico (rios, montanhas)",
                "  ○ Reprodutivo (comportamental, temporal)",
                "  ○ Genético (incompatibilidade)"
            ]
            # Desenhar ilhas para especiação alopátrica
            pygame.draw.ellipse(screen, (80, 120, 180), (WIDTH//2 - 200, 300, 150, 150))
            pygame.draw.ellipse(screen, (80, 120, 180), (WIDTH//2 + 50, 300, 150, 150))
            
        else:  # Evolução
            text = [
                "TEORIAS EVOLUTIVAS",
                "",
                "DARWINISMO:",
                "• Seleção natural",
                "• Sobrevivência do mais apto",
                "",
                "NEODARWINISMO (Síntese Moderna):",
                "• Combina genética com seleção natural",
                "• Mutações como fonte de variação"
            ]
            # Desenhar linha do tempo evolutiva
            pygame.draw.line(screen, TEXT_COLOR, (100, 400), (WIDTH-100, 400), 3)
            pygame.draw.circle(screen, ACCENT, (200, 400), 10)
            pygame.draw.circle(screen, ACCENT, (400, 400), 10)
            pygame.draw.circle(screen, ACCENT, (600, 400), 10)
            pygame.draw.circle(screen, ACCENT, (800, 400), 10)
        
        # Renderizar texto
        for i, line in enumerate(text):
            text_surf = normal_font.render(line, True, TEXT_COLOR)
            screen.blit(text_surf, (50, content_y + i*40))
            
        # Botão de desafio
        challenge_btn = Button(WIDTH//2 - 150, HEIGHT - 100, 300, 60, "RESOLVER DESAFIO")
        challenge_btn.draw(screen)
        
        # Botão voltar
        pygame.draw.rect(screen, (80, 80, 180), (20, 20, 100, 40), border_radius=8)
        back_text = normal_font.render("Voltar", True, TEXT_COLOR)
        screen.blit(back_text, (35, 25))
        
    def draw_score_report(self):
        screen.fill((20, 40, 70))
        
        # Título
        title = heading_font.render("RELATÓRIO DE DESEMPENHO", True, ACCENT)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 50))
        
        # Quadro de notas
        pygame.draw.rect(screen, PANEL_BG, (100, 120, WIDTH-200, 400), border_radius=15)
        
        # Cabeçalho da tabela
        pygame.draw.rect(screen, (0, 100, 100), (120, 150, WIDTH-240, 40), border_radius=8)
        topic_header = normal_font.render("TÓPICO", True, TEXT_COLOR)
        score_header = normal_font.render("NOTA", True, TEXT_COLOR)
        screen.blit(topic_header, (200, 160))
        screen.blit(score_header, (WIDTH - 200, 160))
        
        # Conteúdo da tabela
        y_pos = 210
        for i, topic in enumerate(self.topics):
            pygame.draw.line(screen, (100, 150, 180), (150, y_pos-5), (WIDTH-150, y_pos-5), 1)
            
            topic_text = normal_font.render(topic, True, TEXT_COLOR)
            screen.blit(topic_text, (150, y_pos))
            
            # Gerar nota aleatória para demonstração
            nota = random.randint(7, 10) if i < 5 else random.randint(0, 10)
            score_text = normal_font.render(f"{nota}/10", True, ACCENT if nota >= 7 else ACCENT2)
            screen.blit(score_text, (WIDTH - 150, y_pos))
            
            y_pos += 50
            
        # Nota final
        pygame.draw.line(screen, ACCENT, (150, y_pos+10), (WIDTH-150, y_pos+10), 3)
        final_score = normal_font.render("NOTA FINAL: 8.7/10", True, (0, 220, 180))
        screen.blit(final_score, (WIDTH//2 - final_score.get_width()//2, y_pos+30))
        
        # Comentário do professor
        pygame.draw.rect(screen, PANEL_BG, (100, y_pos+80, WIDTH-200, 100), border_radius=10)
        comment = [
            "Professor: Excelente desempenho geral! Continue explorando os",
            "conceitos de especiação para consolidar seu aprendizado."
        ]
        for i, line in enumerate(comment):
            comment_surf = small_font.render(line, True, TEXT_COLOR)
            screen.blit(comment_surf, (150, y_pos+100 + i*25))
            
        # Botão voltar
        pygame.draw.rect(screen, (80, 80, 180), (20, 20, 100, 40), border_radius=8)
        back_text = normal_font.render("Voltar", True, TEXT_COLOR)
        screen.blit(back_text, (35, 25))
        
    def update(self):
        # Atualizar objetos animados
        for cell in self.cells:
            cell.update()
        for strand in self.dna_strands:
            strand.update()
            
        # Verificar eventos
        mouse_pos = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            if self.current_screen == "menu":
                for i, button in enumerate(self.buttons):
                    button.check_hover(mouse_pos)
                    if button.is_clicked(mouse_pos, event):
                        if i == 0:
                            self.current_screen = "topics"
                        elif i == 1:
                            self.current_screen = "report"
                        elif i == 2:
                            self.running = False
                            
            elif self.current_screen == "topics":
                for button in self.topic_buttons:
                    button.check_hover(mouse_pos)
                    if button.is_clicked(mouse_pos, event):
                        self.current_topic = self.topic_buttons.index(button)
                        self.current_screen = "topic_detail"
                
                # Verificar botão voltar
                if event.type == MOUSEBUTTONDOWN and event.button == 1:
                    if 20 <= mouse_pos[0] <= 120 and 20 <= mouse_pos[1] <= 60:
                        self.current_screen = "menu"
                        
            elif self.current_screen == "topic_detail":
                if event.type == MOUSEBUTTONDOWN and event.button == 1:
                    if 20 <= mouse_pos[0] <= 120 and 20 <= mouse_pos[1] <= 60:
                        self.current_screen = "topics"
            
            elif self.current_screen == "report":
                if event.type == MOUSEBUTTONDOWN and event.button == 1:
                    if 20 <= mouse_pos[0] <= 120 and 20 <= mouse_pos[1] <= 60:
                        self.current_screen = "menu"
    
    def draw(self):
        if self.current_screen == "menu":
            self.draw_menu()
        elif self.current_screen == "topics":
            self.draw_topic_selection()
        elif self.current_screen == "topic_detail":
            self.draw_topic_screen()
        elif self.current_screen == "report":
            self.draw_score_report()
            
        pygame.display.flip()
    
    def run(self):
        while self.running:
            self.update()
            self.draw()
            self.clock.tick(60)

# Executar o jogo
if __name__ == "__main__":
    game = Game()
    game.run()
    pygame.quit()
    sys.exit()