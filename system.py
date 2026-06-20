import math

class PerceptionAI:
    def __init__(self, start_x, start_y):
        # Начальные координаты NPC
        self.npc_x = start_x
        self.npc_y = start_y
        self.view_angle = 0.0 # Направление взгляда в градусах
        self.fov = 90.0       # Угол обзора
        
        # Точки интереса: { 'name': [x, y, weight] }
        self.interest_points = {}

    def update_sensors(self, player_x, player_y, is_moving, sound_volume, is_behind_wall):
        """Обновление данных со всех сенсоров ИИ"""
        self.interest_points.clear()
        
        # Расчет расстояния и угла до игрока
        dx = player_x - self.npc_x
        dy = player_y - self.npc_y
        distance = math.sqrt(dx**2 + dy**2)
        
        # Угол на игрока в радианах и градусах
        angle_to_player = math.degrees(math.atan2(dy, dx))
        angle_diff = abs((angle_to_player - self.view_angle + 180) % 360 - 180)

        # 1. Сенсор Зрения (Visual Sensor)
        if angle_diff <= (self.fov / 2) and not is_behind_wall:
            # Если игрок в зоне видимости и нет стены, интерес максимальный
            visual_interest = max(0.0, 100.0 - distance * 0.1)
            self.interest_points['VISUAL_TARGET'] = [player_x, player_y, visual_interest]

        # 2. Сенсор Слуха (Acoustic Sensor)
        if is_moving and sound_volume > 0:
            # Громкость падает с расстоянием
            perceived_volume = sound_volume / (distance + 1)
            if perceived_volume > 0.1:
                # ИИ запоминает угол и примерное направление шума
                self.interest_points['SOUND_SOURCE'] = [player_x, player_y, perceived_volume * 150.0]

        # 3. Термографический сенсор (Thermal/IR Sensor)
        if is_behind_wall and distance < 15.0:
            # Сквозь стену тепловизор видит только на близком расстоянии (например, 15 юнитов)
            thermal_interest = 80.0 - (distance * 2)
            self.interest_points['THERMAL_SIGNATURE'] = [player_x, player_y, thermal_interest]

    def calculate_next_move(self):
        """Выбор точки с наивысшим уровнем интереса для движения"""
        if not self.interest_points:
            return "[AI STATUS] Патрулирование / Ожидание факторов."
            
        best_target = None
        max_weight = -1.0
        
        for name, data in self.interest_points.items():
            weight = data[2]
            if weight > max_weight:
                max_weight = weight
                best_target = (name, data[0], data[1])
                
        if best_target:
            target_name, tx, ty = best_target
            # Симуляция шага в сторону цели
            return f"[AI ACTION] Движение к источнику '{target_name}' в координаты ({tx}, {ty}) с приоритетом {max_weight:.1f}"


if __name__ == "__main__":
    # Инициализация ИИ в точке (0, 0)
    ai_agent = PerceptionAI(0.0, 0.0)
    
    print("[INFO] Инициализация сенсорного ИИ завершена.")
    
    # Сценарий 1: Игрок далеко за стеной, но бежит и шумит
    print("\n--- Сценарий 1: Игрок шумит за стеной ---")
    ai_agent.update_sensors(player_x=30.0, player_y=40.0, is_moving=True, sound_volume=10.0, is_behind_wall=True)
    print(ai_agent.calculate_next_move())
    
    # Сценарий 2: Игрок подошел очень близко за стеной (работает тепловизор)
    print("\n--- Сценарий 2: Игрок близко за стеной ---")
    ai_agent.update_sensors(player_x=5.0, player_y=5.0, is_moving=False, sound_volume=0.0, is_behind_wall=True)
    print(ai_agent.calculate_next_move())
