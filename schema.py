from pydantic import BaseModel

class FileResponse(BaseModel):
    id: int
    filename: str
    url: str
    filesize: int

    class Config:
        orm_mode = True
