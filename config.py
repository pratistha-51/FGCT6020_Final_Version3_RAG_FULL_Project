"""Settings you may want to change."""
# Pick ONE model. Use the small one if your laptop has 8 GB RAM or less.
# MODEL = "llama3.2:3b"      # 16 GB RAM
MODEL = "llama3.2:1b"    # 8 GB RAM (remove the # on this line and add # to the line above)
VERSION = "v3"
WORLD_FILE = "world.json"  # the author's story world (edit this file to change the world)
TOP_K = 6                  # how many facts the memory search returns each turn
