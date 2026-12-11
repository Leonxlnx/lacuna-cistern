CXXFLAGS=-std=c++20 -ffast-math -O3 -march=native -fopenmp -Wall -I.deps/usr/include
PARTS=pillars vaults shores fountain skiff garden
all: out/lacuna scene
out/lacuna: renderer/*.h renderer/*.cpp
	@mkdir -p out
	g++ $(CXXFLAGS) renderer/main.cpp -l:libembree4.so.4 -o $@
out/%.tri: world/%.py world/geo.py
	python3 -m world.geo $*
scene: $(foreach part,$(PARTS),out/$(part).tri)
.PHONY: all scene
