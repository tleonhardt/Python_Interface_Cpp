#pragma once

#include <stdint.h>

struct MsgMetaData {
    uint32_t type;
    uint32_t job;
    uint32_t size;
};

struct MsgMetaData populate_struct(uint32_t type, uint32_t job, uint32_t size);
