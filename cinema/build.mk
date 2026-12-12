# Build the independent cinema edition. Run from the project root.
include Makefile
.PHONY: cinema
cinema: out/cinema/lacuna out/cinema/skiff.tri out/cinema/court.tri out/cinema/canopy.tri
out/cinema/lacuna: cinema/*.cpp cinema/*.h renderer/math.h cinema/build.mk
	@mkdir -p $(@D)
	g++ $(CXXFLAGS) -iquote renderer cinema/main.cpp -l:libembree4.so.4 -o $@.tmp
	mv $@.tmp $@
out/cinema/%.tri: cinema/%.py world/geo.py
	@mkdir -p $(@D)
	python3 $<
out/cinema/skiff.tri: world/skiff.py
