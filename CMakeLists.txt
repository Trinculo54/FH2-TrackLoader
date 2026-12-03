cmake_minimum_required(VERSION 3.20)
# 0.0.0 until the first merged release (docs/LAYOUT-NOTES.md, "Version"). This is the single source of the version:
# what the mod reports, what CI checks a release tag against, and the DLL's version resource.
project(trackloader VERSION 0.0.0 LANGUAGES C CXX RC)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE Release)
endif()
if(NOT WIN32)
    message(FATAL_ERROR "Targets Windows. On Linux use -DCMAKE_TOOLCHAIN_FILE=cmake/mingw-w64-x86_64.cmake")
endif()

add_compile_definitions(_WIN32_WINNT=0x0A00 WIN32_LEAN_AND_MEAN NOMINMAX)
# CI builds with llvm-mingw (clang), as the other FH2 mods do. MSVC is not refused here, because suderek's loader is
# built with it today; which compilers we keep working is in docs/LAYOUT-NOTES.md, "Compiler".
if(NOT MSVC)
    add_compile_options(-Wall -Wno-missing-field-initializers -fms-extensions)
    add_compile_options("$<$<CONFIG:Release>:-O2;-ffunction-sections;-fdata-sections>")
    add_link_options("$<$<CONFIG:Release>:-Wl,--gc-sections;-s>")
    add_link_options(-static)
endif()

# The FH2 Mod Platform (git submodule): fh2mod.h, and the platform DLLs the zip ships.
add_subdirectory(platform)
configure_file(cmake/version.h.in ${CMAKE_BINARY_DIR}/generated/fh2_version.h)

# The mod: fh2-mods\TrackLoader.dll, from loader/src.
# shortcut: off by default while loader/src holds suderek's sources as moved, unchanged: they still name his local
# include folders and the browser fields of his modified platform. The port to the released platform turns it on.
option(TRACKLOADER_BUILD_LOADER "Build TrackLoader.dll from loader/src" OFF)
file(GLOB LOADER_SOURCES CONFIGURE_DEPENDS loader/src/*.cpp loader/src/*.rc)
if(TRACKLOADER_BUILD_LOADER AND LOADER_SOURCES)
    add_library(trackloader SHARED ${LOADER_SOURCES})
    target_include_directories(trackloader PRIVATE loader/src ${CMAKE_BINARY_DIR}/generated)
    target_link_libraries(trackloader PRIVATE fh2mod_api)
    set_target_properties(trackloader PROPERTIES OUTPUT_NAME TrackLoader PREFIX "")
else()
    message(STATUS "Not building TrackLoader.dll yet: building the platform only.")
endif()

# The loader's native tests: cmake -DTRACKLOADER_TESTS=ON. To be filled from suderek's tests/test_track_*.cpp.
option(TRACKLOADER_TESTS "Build the loader's tests" OFF)
if(TRACKLOADER_TESTS)
    file(GLOB LOADER_TESTS CONFIGURE_DEPENDS loader/tests/*.cpp)
    foreach(test_source ${LOADER_TESTS})
        get_filename_component(test_name ${test_source} NAME_WE)
        add_executable(${test_name} ${test_source})
        target_include_directories(${test_name} PRIVATE loader/src)
        target_link_libraries(${test_name} PRIVATE fh2mod_api)
    endforeach()
endif()
