from fastapi.encoders import jsonable_encoder

def predicament(value):
    try:
        return jsonable_encoder(value)
    except Exception:
        return str(value)
