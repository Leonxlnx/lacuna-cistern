# This edition shares the preceding edition's camera and optical code.
# The build directory keeps all generated headers out of the frozen set.
include cinema/build.mk
OPUS = celestial lapidary vaultmosaic lilies skiff_relics portico tazza lamps loggia piscina
.PHONY: opus details
opus: out/opus/lacuna details out/cinema/skiff.tri out/cinema/court.tri out/cinema/canopy.tri
details: $(foreach part,$(OPUS),out/opus/$(part).tri)
out/opus/%.tri: opus/%.py opus/build.py world/geo.py
	python3 -m opus.build $*
out/opus/lacuna: cinema/*.cpp cinema/*.h opus/*.h opus/*.cpp opus/build.mk renderer/math.h
	mkdir -p out/opus/src
	cp cinema/*.h opus/main.cpp out/opus/src/
	cp opus/*.h out/opus/src/
	sed -i 's|out/cinema|out/opus|g' out/opus/src/fillet.h
	$(CXX) $(CXXFLAGS) -iquote renderer out/opus/src/main.cpp -l:libembree4.so.4 -o $@.tmp
	mv $@.tmp $@
