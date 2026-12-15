import pygame  # pygame help in 2D graphic and also interaction(mouse click, key press)
from collections import deque  # specific tool from certain module

# basic initialization
rows = 50
cols = 50
tile = 10 # pixel size of each tile in the grid

entrance1 = {(7, 44), (8, 44), (9, 44)} #initial entrance coordinates for Map 1 (corridor to room)

#Used to create a 2D grid representing the environment or the robot's map. 
# This also initializes the grid with a default value (e.g., -1 for unknown cells, 0 for free cells, 1 for walls).
def empty_room(default_val):
    grid = []
    for r in range(rows):
        new_row = []
        for c in range(cols):
            new_row.append(default_val)
        grid.append(new_row)
    return grid

#This function generates different predefined maps based on the provided map number.(humare design kiye hue maps)
def sample_maps(map_no):
    enviroment = empty_room(0)

    # Map boundary
    for r in range(rows):
        enviroment[r][0] = 1
        enviroment[r][cols - 1] = 1
    for c in range(cols):
        enviroment[0][c] = 1
        enviroment[rows - 1][c] = 1

    if map_no == 1:
        # inner room boundary
        for r in range(5, 45):
            enviroment[r][5] = 1
            enviroment[r][44] = 1
        for c in range(5, 45):
            enviroment[5][c] = 1
            enviroment[44][c] = 1

        # entrance to the room (corridor se room me jane ka rasta)
        for dr, dc in entrance1:
            enviroment[dr][dc] = 0

        # pos of all 3 objects in the room
        for r in range(10, 14):
            for c in range(10, 15):
                enviroment[r][c] = 2
        for r in range(22, 26):
            for c in range(22, 28):
                enviroment[r][c] = 3
        for r in range(34, 38):
            for c in range(33, 39):
                enviroment[r][c] = 4
        # this boxes list is used to draw the object boxes and labels on the screen during the simulation.
        boxes = [
            ("Object 1", (10, 10, 4, 5)),
            ("Object 2", (22, 22, 4, 6)),
            ("Object 3", (34, 33, 4, 6)),
        ]
        return enviroment, "MAP 1 ", boxes

    elif map_no == 2:
        # Map 2 (office with multiple rooms)
        for c in range(1, cols - 1):
            if c not in (10, 11, 12, 37, 38, 39):
                enviroment[24][c] = 1
        for r in range(1, 24):
            if r not in (10, 11, 12):
                enviroment[r][24] = 1
        # position of three object
        for r in range(8, 12):
            for c in range(8, 13):
                enviroment[r][c] = 2
        for r in range(8, 12):
            for c in range(34, 40):
                enviroment[r][c] = 3
        for r in range(34, 38):
            for c in range(21, 27):
                enviroment[r][c] = 4

        boxes = [
            ("Object 1", (8, 8, 4, 5)),
            ("Object 2", (8, 34, 4, 6)),
            ("Object 3", (34, 21, 4, 6)),
        ]
        return enviroment, "Map 2: Multi-Room Office", boxes

    else:
        #Map 3 (WAREHOUSE MAZE)
        for r in range(1, 36):
            enviroment[r][13] = 1
        for r in range(14, rows - 1):
            enviroment[r][25] = 1
        for r in range(1, 36):
            enviroment[r][37] = 1
        #position of three object 
        for r in range(6, 10):
            for c in range(4, 9):
                enviroment[r][c] = 2
        for r in range(38, 42):
            for c in range(17, 22):
                enviroment[r][c] = 3
        for r in range(6, 10):
            for c in range(41, 46):
                enviroment[r][c] = 4

        boxes = [
            ("Object 1", (6, 4, 4, 5)),
            ("Object 2", (38, 17, 4, 5)),
            ("Object 3", (6, 41, 4, 5)),
        ]
        return enviroment, "Map 3: Warehouse Maze", boxes


#Check if the robot is in the corridor or not
def corridor(enviroment, r, c):
    inside_room = (5 <= r <= 44) and (5 <= c <= 44)
    return (not inside_room) and (enviroment[r][c] == 0)

#check if the robot is in the room or not
def room(r, c):
    return (5 <= r <= 44) and (5 <= c <= 44)


#placement of robot by user click and check if the robot is in the corridor or not
def placementofrobot(map_no, enviroment, r, c):
    #loop is used to check if the clicked position is within the grid boundaries and is a free cell (value 0).
    if r < 0 or r >= rows or c < 0 or c >= cols:
        return False
    if enviroment[r][c] != 0:
        return False
    if map_no == 1:
        return corridor(enviroment, r, c)
    return True


#scanning the area around the robot and updating the robot's map with the detected objects
#  by making a circular scan of radius 2 around the robot's position.
#  If any objects are found, they are added to the found_objects dictionary with their coordinates.
def scan_area(bot_r, bot_c, enviroment, robot_map, found_objects):
     #here bot_r and bot_c are the robot's current row and column positions, respectively.
    radius = 2  # radius of the circular scan
    for dr in range(-radius, radius + 1): # loop through the rows within the scan radius
        for dc in range(-radius, radius + 1): # loop through the columns within the scan radius
            if (dr * dr + dc * dc) <= 5: # check if the cell is within the circular scan area (using the equation of a circle)
                nr = bot_r + dr # calculate the new row position based on the robot's position and the current offset
                nc = bot_c + dc # calculate the new column position based on the robot's position and the current offset
                if 0 <= nr < rows and 0 <= nc < cols: # check if the new position is within the grid boundaries
                    cell_type = enviroment[nr][nc] # get the type of cell from the environment (0 for free, 1 for wall, 2/3/4 for objects)
                    robot_map[nr][nc] = cell_type# update the robot's map with the detected cell type

                    if cell_type in (2, 3, 4): # if the detected cell is an object (2, 3, or 4), add its coordinates to the found_objects dictionary
                        name = "Object " + str(cell_type - 1) # create a name for the object based on its type (e.g., "Object 1" for type 2)
                        if (nr, nc) not in found_objects[name]: # check if the object has already been recorded in the found_objects dictionary to avoid duplicates
                            found_objects[name].append((nr, nc))# add the coordinates of the detected object to the corresponding list in the found_objects dictionary


#Actuall implementation of frontier detection algorithm.
# It checks each cell in the robot's map to see if it is a free cell (value 0) and not blocked.
# If it is a free cell, it checks its neighbors to see if any of them are unknown cells (value -1).
# If so, it adds the free cell to the list of frontiers.
# The function also allows filtering frontiers based on whether they are in corridors or rooms,
# depending on the specified area parameter.
def get_frontiers(robot_map, enviroment=None, area="ALL", blocked=None): 
    #define a function to get the frontiers in the robot's map, with optional parameters for the environment, area type, and blocked cells
    if blocked is None: # if no blocked cells are provided, initialize an empty set for blocked cells.loop for each cell in the robot's map to check if it is a free cell (value 0) and not blocked.
        blocked = set()

    frontier_list = [] 
    neighbors = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    for r in range(rows): #This loop is used to iterate through each cell in the robot's map
        for c in range(cols): #This is used for  
            if (r, c) in blocked or robot_map[r][c] != 0: # This condition checks if the current cell (r, c) is in the blocked set or if it is not a free cell (value 0). If either condition is true, it skips to the next iteration of the loop.
                continue
            if area == "CORRIDOR" and not corridor(enviroment, r, c):
                continue
            if area == "ROOM" and not room(r, c):
                continue

            for dr, dc in neighbors:  # This loop is used to check the neighboring cells of the current cell (r, c) to see if any of them are unknown cells (value -1).
                nr = r + dr
                nc = c + dc
                if 0 <= nr < rows and 0 <= nc < cols: # codition checks if the neighboring cell (nr, nc) is within the grid boundaries. If it is, it proceeds to check the following conditions:
                    if area == "CORRIDOR" and not corridor(enviroment, nr, nc):
                        continue
                    if robot_map[nr][nc] == -1:
                        frontier_list.append((r, c))
                        break
    return frontier_list

#Actuall impplementation of BFS algorithm to find the shortest walkable path. 
# Breadth-First Search (BFS) algorithm to find the shortest walkable path.
# It starts from the robot's current position and expands step-by-step using a queue (deque)( jo specific tool liya)
# until it reaches the nearest goal cell (a frontier, doorway, or object). ( shortest path entrance and object ke pass jane ka)
def shortest_path(robot_map, start, goals, enviroment=None, area="ALL", blocked=None): # defining a function to find the shortest path in the robot's map, with parameters for the robot's map, starting position, goal positions, environment, area type, and blocked cells
    if len(goals) == 0: #condition checks if the list of goal positions is empty. If it is, the function returns an empty list, indicating that there are no goals to reach.
        return []
    if blocked is None:
        blocked = set()

    goal_set = set(goals) # initializes a set of goal positions for faster lookup during the search process. The set allows for O(1) average time complexity when checking if a cell is a goal.
    queue = deque([[start]])# for BFS, a queue is initialized with in the form of a deque containing a list with the starting position. This queue will be used to explore paths step-by-step.
    visited = {start} # initializes a set of visited cells to keep track of which cells have already been explored. This prevents revisiting cells and ensures that the search progresses efficiently.
    neighbors = [(-1, 0), (1, 0), (0, -1), (0, 1)] 

    while len(queue) > 0: #Here the loop is 
        path = queue.popleft()
        r, c = path[-1]

        if (r, c) in goal_set:
            return path

        for dr, dc in neighbors:
            nr = r + dr
            nc = c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                if (nr, nc) in visited or (nr, nc) in blocked:
                    continue
                if robot_map[nr][nc] != 0:
                    continue
                if area == "CORRIDOR" and not corridor(enviroment, nr, nc):
                    continue

                visited.add((nr, nc))
                queue.append(path + [(nr, nc)])
    return []


# Finds all walkable floor cells (value 0) directly touching a discovered object.
# Since the robot cannot step inside solid objects (values 2, 3, 4), BFS targets these cells.
def get_touching_floor(robot_map, obj_cells): # define a function to get all walkable floor cells directly touching a discovered object, with parameters for the robot's map and the object's cell coordinates
    floor_cells = set()
    neighbors = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    for r, c in obj_cells:
        for dr, dc in neighbors:
            nr = r + dr
            nc = c + dc
            if 0 <= nr < rows and 0 <= nc < cols and robot_map[nr][nc] == 0:
                floor_cells.add((nr, nc))
    return list(floor_cells)


# Temporarily blocks one direction (right or down) next to the user's starting click
# so the robot explores Direction 1 along the outer corridor first before returning to test Direction 2.
def block_one_side(start_pos):
    sr, sc = start_pos
    blocked = set()
    if sr in range(1, 5) or sr in range(45, 49):
        for r in range(1, rows - 1):
            if abs(r - sr) <= 3 and sc + 1 < cols:
                blocked.add((r, sc + 1))
    else:
        for c in range(1, cols - 1):
            if abs(c - sc) <= 3 and sr + 1 < rows:
                blocked.add((sr + 1, c))
    return blocked


# Main simulation function that initializes Pygame, handles mouse/keyboard inputs,
# controls the robot's exploration states, and renders the live 2D map.
def run_simulator():
    pygame.init() #initializing pygame library to set up the graphical window and handle user inputs.
    win_width = cols * tile  #window size according to row ad col 
    win_height = rows * tile
    screen = pygame.display.set_mode((win_width, win_height)) # display window with specified width and height in pixels
    pygame.display.set_caption("Frontier Exploration Stimulator") # for caption of window
    clock = pygame.time.Clock() # time control to manage the frame rate of the simulation, ensuring smooth rendering and consistent timing for robot 
    font_label = pygame.font.SysFont("arial", 12, bold=True) # decoration 
  # This section initializes the stimulation environment, including the robot's map, found objects, starting position, and exploration phase. It also sets up the main loop to handle user inputs and control the robot's exploration behavior
    map_no = 1
    enviroment, map_name, obj_boxes = sample_maps(map_no) #initializes the environment, map name, and object boxes based on the selected map number. The sample_maps function generates the predefined maps and returns the necessary information for the simulation.
    robot_map = empty_room(-1)  # basicaally function called to create a 2D grid representing the robot's map, initialized with -1 for unknown cells. This grid will be updated as the robot explores the environment and discovers objects.
    found_objects = {"Object 1": [], "Object 2": [], "Object 3": []}
# this part initializes a dictionary to keep track of the discovered objects during the robot's exploration. Each object is represented by a key (e.g., "Object 1") and its corresponding value is a list that will store the coordinates of the detected cells for that object.
    start_pos = None # initialization by user 
    bot_pos = None
    door_pos = None
    move_queue = [] #stores the sequence of moves the robot will take to reach its next target and for calculation of shortest pat
    frontiers = [] #
    side_blocker = set() #used to temporarily block one direction next to the user's starting click, ensuring that the robot explores one direction along the outer corridor before returning to test the other direction.
    step_count = 0 #for counting the total steps
    phase = "WAITING_CLICK"

    best_door_path = []
    best_object_paths = {}

    print(f"Loaded {map_name}. Click on any light-gray floor to place the robot!")
    print("Controls: Press [1], [2], or [3] to switch maps | Press [R] to reset.")

    running = True
    while running: #loop for continuously running the simulation until the user decides to quit. It handles events, updates the robot's position and exploration state, and renders the live 2D map on the screen.
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_r):
                    if event.key == pygame.K_1:
                        map_no = 1
                    elif event.key == pygame.K_2:
                        map_no = 2
                    elif event.key == pygame.K_3:
                        map_no = 3

                    #This block is for robot to reset itself dpending on the key pressed by user. 1 is for wall, 0 is for free space and -1 is for object
                    enviroment, map_name, obj_boxes = sample_maps(map_no) # for each map number, the corresponding environment and object boxes are generated using the sample_maps function . This allows the user to switch between different predefined maps during the simulation.
                    robot_map = empty_room(-1)
                    found_objects = {"Object 1": [], "Object 2": [], "Object 3": []}
                    start_pos = None
                    bot_pos = None
                    door_pos = None
                    move_queue = []
                    frontiers = []
                    side_blocker = set()
                    step_count = 0
                    phase = "WAITING_CLICK"
                    best_door_path = []
                    best_object_paths = {}
                    print(f"\nLoaded {map_name}. Click to place the robot!")

            elif event.type == pygame.MOUSEBUTTONDOWN and phase == "WAITING_CLICK": # for mouse click event, it checks if the user has clicked on a valid floor tile to place the robot. If the clicked position is valid, it sets the starting position of the robot, scans the surrounding area, and transitions to the appropriate exploration phase based on the selected map.
                mx, my = pygame.mouse.get_pos() # After the user clicks on the window, this line retrieves the current position of the mouse cursor in pixels (mx, my). These coordinates are used to determine which tile in the grid was clicked.
                clicked_c = mx // tile  # x and y coordinates 
                clicked_r = my // tile

                # This condition checks if the clicked position is valid for placing the robot. It calls the placementofrobot function, which verifies if the clicked cell is within the grid boundaries, is a free cell (value 0), and meets the specific criteria for the selected map (e.g., being in a corridor for Map 1). If the 
                if placementofrobot(map_no, enviroment, clicked_r, clicked_c):
                    start_pos = (clicked_r, clicked_c)
                    bot_pos = start_pos
                    scan_area(clicked_r, clicked_c, enviroment, robot_map, found_objects)
                    if map_no == 1:
                        side_blocker = block_one_side(start_pos)
                        phase = "BRANCH_1"
                    else:
                        phase = "EXPLORING"
                    print(f"Robot started at {start_pos} | Phase: {phase}")

        # Map 1: Bi-directional corridor check -> Room exploration
        if map_no == 1:
            spotted_doors = [d for d in entrance1 if robot_map[d[0]][d[1]] == 0]

            if phase == "BRANCH_1" and not move_queue:
                frontiers = get_frontiers(robot_map, enviroment, "CORRIDOR", side_blocker)
                if spotted_doors and step_count > 5:
                    frontiers = []
                path = shortest_path(robot_map, bot_pos, frontiers, enviroment, "CORRIDOR", side_blocker)
                if len(path) > 1:
                    move_queue = path[1:]
                else:
                    phase = "RETURN_START"
                    back = shortest_path(robot_map, bot_pos, [start_pos], enviroment, "CORRIDOR")
                    move_queue = back[1:] if len(back) > 1 else []

            elif phase == "RETURN_START" and not move_queue:
                phase = "BRANCH_2"

            elif phase == "BRANCH_2" and not move_queue:
                frontiers = get_frontiers(robot_map, enviroment, "CORRIDOR")
                path = shortest_path(robot_map, bot_pos, frontiers, enviroment, "CORRIDOR")
                if len(path) > 1:
                    move_queue = path[1:]
                else:
                    phase = "GO_ENTRANCE"
                    to_start = shortest_path(robot_map, bot_pos, [start_pos], enviroment, "CORRIDOR")
                    door_pos = (8, 44) if (8, 44) in spotted_doors else (spotted_doors[0] if spotted_doors else (8, 44))
                    best_door_path = shortest_path(robot_map, start_pos, [door_pos])
                    move_queue = (to_start[1:] if len(to_start) > 1 else []) + (best_door_path[1:] if len(best_door_path) > 1 else [])

            elif phase == "GO_ENTRANCE" and not move_queue:
                phase = "ROOM_EXPLORE"

            elif phase == "ROOM_EXPLORE" and not move_queue:
                frontiers = get_frontiers(robot_map, enviroment, "ROOM")
                path = shortest_path(robot_map, bot_pos, frontiers)
                if len(path) > 1:
                    move_queue = path[1:]
                else:
                    phase = "DONE"
                    for name, cells in found_objects.items():
                        touching = get_touching_floor(robot_map, cells)
                        best_object_paths[name] = shortest_path(robot_map, door_pos, touching)

                    unknown = sum(row.count(-1) for row in robot_map)
                    pct = (((rows * cols) - unknown) / (rows * cols)) * 100
                    print(f"\n=== {map_name} EXPLORATION COMPLETE ===")
                    print(f"Explored: {pct:.1f}% | Unknown Left: {unknown} | Total Steps: {step_count}")
                    print(f"Start Pos: {start_pos} | Entrance Pos: {door_pos}")
                    print(f"Shortest Start -> Entrance [{max(0, len(best_door_path) - 1)} steps]: {best_door_path}")
                    for name in ["Object 1", "Object 2", "Object 3"]:
                        p = best_object_paths.get(name, [])
                        print(f"{name} {found_objects[name]} -> Entrance dist [{max(0, len(p) - 1)} steps]: {p}")

        # Maps 2 & 3: Direct full-map exploration
        else:
            if phase == "EXPLORING" and not move_queue:
                frontiers = get_frontiers(robot_map)
                path = shortest_path(robot_map, bot_pos, frontiers)
                if len(path) > 1:
                    move_queue = path[1:]
                else:
                    phase = "DONE"
                    for name, cells in found_objects.items():
                        touching = get_touching_floor(robot_map, cells)
                        best_object_paths[name] = shortest_path(robot_map, start_pos, touching)

                    unknown = sum(row.count(-1) for row in robot_map)
                    pct = (((rows * cols) - unknown) / (rows * cols)) * 100
                    print(f"\n=== {map_name} EXPLORATION COMPLETE ===")
                    print(f"Explored: {pct:.1f}% | Unknown Left: {unknown} | Total Steps: {step_count}")
                    print(f"Start Pos: {start_pos}")
                    for name in ["Object 1", "Object 2", "Object 3"]:
                        p = best_object_paths.get(name, [])
                        print(f"{name} {found_objects[name]} -> Start dist [{max(0, len(p) - 1)} steps]: {p}")

        # Advance robot by 1 step per frame
        if len(move_queue) > 0:
            bot_pos = move_queue.pop(0)
            step_count += 1
            scan_area(bot_pos[0], bot_pos[1], enviroment, robot_map, found_objects)

        # Drawing on screen
        screen.fill((30, 32, 38))

        for r in range(rows):
            for c in range(cols):
                box = (c * tile, r * tile, tile, tile)
                if phase == "WAITING_CLICK":
                    if placementofrobot(map_no, enviroment, r, c):
                        color = (225, 232, 240)
                    elif enviroment[r][c] == 1:
                        color = (15, 15, 18)
                    else:
                        color = (45, 48, 55)
                else:
                    val = robot_map[r][c]
                    if val == -1:
                        color = (48, 50, 58)
                    elif val == 1:
                        color = (15, 15, 18)
                    else:
                        color = (248, 249, 250)
                pygame.draw.rect(screen, color, box)

        # Draw discovered object boxes and labels
        for name, (r0, c0, h, w) in obj_boxes:
            if len(found_objects[name]) > 0:
                rect = (c0 * tile, r0 * tile, w * tile, h * tile)
                pygame.draw.rect(screen, (255, 255, 255), rect)
                pygame.draw.rect(screen, (15, 15, 18), rect, 2)
                lbl = font_label.render(name.lower(), True, (15, 15, 18))
                screen.blit(lbl, (c0 * tile + 4, r0 * tile + (h * tile) // 2 - 6))

        # Draw green frontier dots
        if phase in ("BRANCH_1", "BRANCH_2", "ROOM_EXPLORE", "EXPLORING"):
            for fr, fc in frontiers:
                pygame.draw.circle(screen, (46, 204, 113), (fc * tile + tile // 2, fr * tile + tile // 2), 3)

        # Helper to draw smooth path lines
        def draw_line(coords, color, thickness):
            if len(coords) > 1:
                points = [(c * tile + tile // 2, r * tile + tile // 2) for r, c in coords]
                pygame.draw.lines(screen, color, False, points, thickness)

        if phase != "DONE" and move_queue and bot_pos:
            draw_line([bot_pos] + move_queue, (52, 152, 219), 2)

        if phase == "DONE":
            if map_no == 1:
                draw_line(best_door_path, (0, 180, 240), 4)
            for p in best_object_paths.values():
                draw_line(p, (230, 140, 20), 3)

        # Draw green Start dot
        if start_pos:
            pygame.draw.circle(screen, (39, 174, 96), (start_pos[1] * tile + tile // 2, start_pos[0] * tile + tile // 2), 5)

        # Draw yellow Entrance square (Map 1)
        if door_pos:
            pygame.draw.rect(screen, (241, 196, 15), (door_pos[1] * tile + 2, door_pos[0] * tile + 2, tile - 4, tile - 4), 2)

        # Draw red Robot circle
        if bot_pos:
            bx = bot_pos[1] * tile + tile // 2
            by = bot_pos[0] * tile + tile // 2
            pygame.draw.circle(screen, (231, 76, 60), (bx, by), 6)
            pygame.draw.circle(screen, (255, 255, 255), (bx, by), 6, 1)

        pygame.display.flip()
        clock.tick(18)

    pygame.quit()


if __name__ == "__main__":
    run_simulator() 