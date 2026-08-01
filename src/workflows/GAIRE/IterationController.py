def iteration_controller_node (state : dict) -> dict :
    count = state.get("current_iteration" , 0)
    return {"current_iteration" : count+1}

def route_next_step (state : dict) -> str :
    count = state.get("current_iteration" , 0)
    limit = state.get("max_iterations" , 5)
    if count>=limit :
        return "synthesis"
    if state.get("is_converged" , False) :
        return "synthesis"
    return "research"