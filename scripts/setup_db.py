from atlas.persistence import persistence

with persistence():
    print("checkpoint and store tables are ready")