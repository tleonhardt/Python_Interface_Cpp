#include "metadata.h"

struct MsgMetaData populate_struct(uint32_t type, uint32_t job, uint32_t size)
{
    struct MsgMetaData message = {type, job, size};
    return message;
}
