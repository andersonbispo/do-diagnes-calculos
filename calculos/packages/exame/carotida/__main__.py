from calculos import Carotida


def main(args):
    carotida = Carotida(args)
    response = {
        "body": carotida.montar(),
        "statusCode": 200,
        "headers": {
            "Content-Type": "application/json"
        }
    }
    return response
