#pragma once
#include <cstddef>
#include <cstdint>

namespace TrackVisit {
struct Client {
    uint32_t size;
    void* user;
    void (*tick)(void*, void*, int);
    bool (*allowNativePauseDispatch)(void*);
};
struct Api {
    uint32_t size;
    int (*attach)(const Client*, char*, size_t);
    int (*acquire)(char*, size_t);
    int (*release)(char*, size_t);
    int (*held)();
};
}
