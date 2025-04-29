import enum

class ClassType(str, enum.Enum):
    INDIVIDUAL = "individual"
    GROUP = "group"
    WORKSHOP = "workshop"
    SEMINAR = "seminar"
    COURSE = "course"
    VIRTUAL_INDIVIDUAL = "virtual_individual"
    VIRTUAL_GROUP = "virtual_group"
    VIRTUAL_WORKSHOP = "virtual_workshop"
    VIRTUAL_SEMINAR = "virtual_seminar"
    VIRTUAL_COURSE = "virtual_course"
