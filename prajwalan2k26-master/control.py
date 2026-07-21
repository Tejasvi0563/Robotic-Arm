import pygame
import math

# --- CONFIGURATION ---
WIDTH, HEIGHT = 750, 600
WHITE = (255, 255, 255)
BLACK = (51, 51, 51)
RED = (231, 76, 60)
BLUE = (52, 152, 219)
GREEN = (46, 204, 113)
PURPLE = (108, 92, 231)
GRAY = (127, 140, 141)

# Link Lengths
L1, L2, L3, L_ISO = 200, 130, 100, 80

class KinematicSystem:
    def __init__(self):
        self.base = [450, 550]
        self.joint1 = [450, 350]
        self.joint2 = [550, 400]
        self.joint3 = [550, 300]
        self.center3 = [150, 150]
        self.p3 = [220, 200]
        self.dragging = None

    def dist(self, p1, p2):
        return math.hypot(p1[0] - p2[0], p1[1] - p2[1])

    def update_positions(self, target, mx, my):
        if target == 'joint1':
            ang = math.atan2(my - self.base[1], mx - self.base[0])
            self.joint1[0] = self.base[0] + L1 * math.cos(ang)
            self.joint1[1] = self.base[1] + L1 * math.sin(ang)
            # Cascade movement to children
            self.update_positions('joint2', self.joint2[0], self.joint2[1])

        elif target == 'joint2':
            ref = -math.pi / 2  # Vertical up reference
            ang = math.atan2(my - self.joint1[1], mx - self.joint1[0])
            diff = ang - ref
            
            # Normalization
            diff = (diff + math.pi) % (2 * math.pi) - math.pi
            
            # Hard Clamp: Stay at 0 or 180, no jumping
            if diff < 0: diff = 0
            if diff > math.pi: diff = math.pi
            
            self.joint2[0] = self.joint1[0] + L2 * math.cos(ref + diff)
            self.joint2[1] = self.joint1[1] + L2 * math.sin(ref + diff)
            self.update_positions('joint3', self.joint3[0], self.joint3[1])

        elif target == 'joint3':
            ref = math.atan2(self.joint2[1] - self.joint1[1], self.joint2[0] - self.joint1[0])
            ang = math.atan2(my - self.joint2[1], mx - self.joint2[0])
            diff = ang - ref
            
            diff = (diff + math.pi) % (2 * math.pi) - math.pi

            # Hard Clamp: Link 3 cannot swing past Link 2 axis
            if diff < -math.pi: diff = -math.pi
            if diff > 0: diff = 0

            self.joint3[0] = self.joint2[0] + L3 * math.cos(ref + diff)
            self.joint3[1] = self.joint2[1] + L3 * math.sin(ref + diff)

        elif target == 'p3':
            ang = math.atan2(my - self.center3[1], mx - self.center3[0])
            self.p3[0] = self.center3[0] + L_ISO * math.cos(ang)
            self.p3[1] = self.center3[1] + L_ISO * math.sin(ang)

    def get_deg(self, p, o, ref):
        a = math.atan2(p[1] - o[1], p[0] - o[0]) - ref
        a = (a + math.pi) % (2 * math.pi) - math.pi
        deg = abs(math.degrees(a))
        return round(min(deg, 180.0), 1)

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Kinematic Chain - Python Version")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 14)
    bold_font = pygame.font.SysFont("Arial", 14, bold=True)
    
    sys = KinematicSystem()

    running = True
    while running:
        mx, my = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                if sys.dist((mx, my), sys.joint1) < 15: sys.dragging = 'joint1'
                elif sys.dist((mx, my), sys.joint2) < 15: sys.dragging = 'joint2'
                elif sys.dist((mx, my), sys.joint3) < 15: sys.dragging = 'joint3'
                elif sys.dist((mx, my), sys.p3) < 15: sys.dragging = 'p3'
            
            if event.type == pygame.MOUSEBUTTONUP:
                sys.dragging = None

        if sys.dragging:
            sys.update_positions(sys.dragging, mx, my)

        # --- DRAWING ---
        screen.fill(WHITE)

        # Reference Lines (Dashed effect)
        pygame.draw.line(screen, (200, 200, 200), sys.joint1, (sys.joint1[0], sys.joint1[1] - 60), 1)

        # Links
        pygame.draw.line(screen, BLACK, sys.base, sys.joint1, 6)
        pygame.draw.line(screen, BLACK, sys.joint1, sys.joint2, 6)
        pygame.draw.line(screen, BLACK, sys.joint2, sys.joint3, 6)
        pygame.draw.line(screen, PURPLE, sys.center3, sys.p3, 6)

        # Nodes
        nodes = [
            (sys.base, BLACK, "FIXED BASE"),
            (sys.joint1, RED, "Joint 1"),
            (sys.joint2, BLUE, "Joint 2"),
            (sys.joint3, GREEN, "Joint 3"),
            (sys.center3, BLACK, "Center"),
            (sys.p3, PURPLE, "theta 3")
        ]
        
        for pos, color, label in nodes:
            pygame.draw.circle(screen, color, (int(pos[0]), int(pos[1])), 8)
            lbl = bold_font.render(label, True, BLACK)
            screen.blit(lbl, (pos[0] + 12, pos[1] - 7))

        # Angle Readouts
        theta2 = sys.get_deg(sys.joint2, sys.joint1, -math.pi/2)
        theta1 = sys.get_deg(sys.joint3, sys.joint2, math.atan2(sys.joint2[1]-sys.joint1[1], sys.joint2[0]-sys.joint1[0]))
        
        t_text = font.render(f"theta1: {theta1} deg | theta2: {theta2} deg", True, BLACK)
        screen.blit(t_text, (WIDTH // 2 - 100, 20))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()

if __name__ == "__main__":
    main()