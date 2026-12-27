import sys; sys.path.insert(0,'tools'); import fc
print(fc.lua(f'flycast.memory.write8({sys.argv[1]},{sys.argv[2]}); return flycast.memory.read8({sys.argv[1]})'))
