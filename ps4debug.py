import pygame

BUTTONS = ["Cross", "Circle", "Square", "Triangle", "Share", "PS", "Options",
           "L3", "R3", "L1", "R1", "Up", "Down", "Left", "Right", "Touchpad"]
AXES = ["LX", "LY", "RX", "RY", "L2", "R2"]

pygame.init()
pygame.joystick.init()
screen = pygame.display.set_mode((420, 460))
font = pygame.font.SysFont(None, 24)
clock = pygame.time.Clock()

joysticks = {}  # instance_id -> Joystick (must keep references)

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.JOYDEVICEADDED:
            joy = pygame.joystick.Joystick(event.device_index)
            joysticks[joy.get_instance_id()] = joy
            print("Connected:", joy.get_name())
        elif event.type == pygame.JOYDEVICEREMOVED:
            joysticks.pop(event.instance_id, None)
            print("Disconnected")

    screen.fill((20, 20, 20))
    y = 10
    if not joysticks:
        screen.blit(font.render("No controller connected", True, (200, 200, 200)), (10, y))

    for joy in joysticks.values():
        screen.blit(font.render(joy.get_name(), True, (255, 255, 255)), (10, y))
        y += 30

        for i in range(joy.get_numaxes()):
            value = joy.get_axis(i)
            label = AXES[i] if i < len(AXES) else f"Axis {i}"
            screen.blit(font.render(f"{i} {label}: {value:+.2f}", True, (150, 200, 255)), (10, y))
            y += 24

        y += 10
        for i in range(joy.get_numbuttons()):
            pressed = joy.get_button(i)
            label = BUTTONS[i] if i < len(BUTTONS) else f"Button {i}"
            color = (80, 255, 80) if pressed else (120, 120, 120)
            screen.blit(font.render(f"{i} {label}", True, color), (10 + (i % 2) * 200, y + (i // 2) * 22))
        y += 22 * ((joy.get_numbuttons() + 1) // 2)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()