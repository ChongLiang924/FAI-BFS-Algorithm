import time
import tracemalloc
from collections import deque

# 1. Helper Functions
def format_state_detailed(state, total_m=3, total_c=3):
    # m = missionaries (good)
    # c = cannibals (bad)
    # b = boat
    m_left, c_left, b = state
    m_right = total_m - m_left
    c_right = total_c - c_left
    
    if b == 1:
        b_str = 'B:L'
    else:
        b_str = 'B:R'
    # b = 1 (boat = left) , b = 0 (boat = right)
    return f"L:{m_left}M {c_left}C | {b_str} | R:{m_right}M {c_right}C"
    # return the left and right situation

def get_move_details(state1, state2):
    # calculate who goes to the boat
    m1, c1, b1 = state1
    m2, c2, b2 = state1
    m1, c1, b1 = state1
    m2, c2, b2 = state2
    
    if b1 == 1: # left to right
        dm = m1 - m2
        dc = c1 - c2
        return f"{dm}M {dc}C (L -> R)"
    else:       # right to left
        dm = m2 - m1
        dc = c2 - c1
        return f"{dm}M {dc}C (R -> L)"

def is_valid(state, total_m=3, total_c=3):
    # unpack to get the number of left missionaries and cannibals
    # use the total of missionaries and cannibals mines left missionaries and cannibals
    # get the right side missionaries and connibals
    m_left, c_left, b_left = state
    m_right = total_m - m_left
    c_right = total_c - c_left

    # Check the number of the left side missionaries and cannibals (can not more than 3 or less than 0)
    if m_left < 0 or c_left < 0 or m_left > total_m or c_left > total_c:
        return False
    
    # Check the left missionaries is more than left cannibals (otherwise, missionaries get eaten)
    if m_left > 0 and m_left < c_left:
        return False
    
    # Check the right missionaries is more than left cannibals (otherwise, missionaries get eaten)
    if m_right > 0 and m_right < c_right:
        return False
        
    return True

def get_successors(state):
    m, c, b = state
    # store all the possible save step
    successors = []
    # Possible moves: (missionaries, cannibals) in the boat
    moves = [(1, 0), (2, 0), (0, 1), (0, 2), (1, 1)]

    # dm = number of missionaries go to the boat
    # dc = number of cannibal go to the boat
    for dm, dc in moves:
        if b == 1: # Boat is on the left, moving to right
            new_state = (m - dm, c - dc, 0)
        else:      # Boat is on the right, moving to left
            new_state = (m + dm, c + dc, 1)

        # check the move is save or not
        if is_valid(new_state):
            successors.append(new_state)
            
    return successors


# 2. Breadth-First Search (BFS) Algorithm
def bfs(start_state, goal_state):
    # If we are already at the goal
    if start_state == goal_state:
        return [start_state], 0

    # frontier = store the current step , and the other step line up
    # e.g. a go to b , and b can go to c, d ,e, f, g
    #  first one , store [a,b,c]
    # second store [a,b,d]
    # third store [a,b,e]
    frontier = deque([(start_state, [start_state])])
    # explored use to avoid loop
    # if all of the possible step for b already done , b will store in the explored
    explored = set()
    # calculate the number of computer to expanded to find the correct path
    nodes_expanded = 0

    # take the first one in the frontier
    while frontier:
        current_state, path = frontier.popleft()
        # add b to the explored avoid loop
        explored.add(current_state)
        nodes_expanded += 1

        # expand all the possible of b can travel e.g. c,d,e,f,g
        for neighbor in get_successors(current_state):
            # check is any path of b are in the explored or already in the frontier
            if neighbor not in explored and neighbor not in [state for state, _ in frontier]:
                # check after move to the next step it is there final state
                if neighbor == goal_state:
                    return path + [neighbor], nodes_expanded
                # if not then add to the frontier
                frontier.append((neighbor, path + [neighbor]))

    # if can not success then this
    return None, nodes_expanded


# 3. Experiment Runner (Matching Teammate's Format)
def run_experiment():
    # test data (test_data , final_state)
    test_sets = [
        ((0, 2, 1), (1, 1, 0)),
        ((0, 0, 0), (0, 1, 1)),
        ((3, 1, 1), (0, 0, 0)),
        ((0, 2, 0), (0, 1, 1)),
        ((3, 3, 1), (0, 2, 1)),
        ((3, 2, 1), (0, 2, 1)),
        ((0, 1, 0), (2, 2, 0)),
        ((0, 1, 1), (3, 0, 0)),
        ((2, 2, 1), (0, 0, 0)),
        ((3, 1, 0), (2, 2, 1))
    ]

    # start calculating memory
    tracemalloc.start()

    for i, (start, goal) in enumerate(test_sets, 1):
        print("=" * 80)
        print(f"SET {i} - BREADTH-FIRST SEARCH RESULT")
        print("=" * 80)
        
        print(f"Start: {format_state_detailed(start)}")
        print(f"Goal : {format_state_detailed(goal)}")
        
        tracemalloc.clear_traces()
        
        # record the start time
        start_time = time.perf_counter()
        
        path, expanded = bfs(start, goal)

        # record the end time
        end_time = time.perf_counter()
        
        # get memory usage
        current, peak = tracemalloc.get_traced_memory()
        peak_kb = peak / 1024
        
        # calculate the time used to finish it
        elapsed_time = end_time - start_time

        # Determine the result
        if path:
            status = "SOLVED"
            steps = len(path) - 1 # Number of transitions
            print(f"Status: {status}\n")
            print("--- Solution Path ---")
            print(f"Step 0 (Start): {format_state_detailed(path[0])}")
            
            for step_idx in range(1, len(path)):
                prev_state = path[step_idx - 1]
                curr_state = path[step_idx]
                move_str = get_move_details(prev_state, curr_state)
                
                print(f"Step {step_idx}: {move_str}")
                print(f"        {format_state_detailed(curr_state)}")
                
        else:
            status = "FAILED"
            steps = 0
            print(f"Status: {status}\n")
            
        # Print the result
        print("\n--- Performance Statistics ---")
        print(f"States Expanded : {expanded}")
        print(f"Steps Taken     : {steps}")
        print(f"Time Taken      : {elapsed_time:.6f} s")
        print(f"Peak Memory     : {peak_kb:.2f} KB\n")

    tracemalloc.stop()

# Run the program
if __name__ == "__main__":
    run_experiment()