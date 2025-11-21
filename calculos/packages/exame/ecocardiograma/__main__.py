from calculos import Ecocardiograma


def main(args):
    ecocardiograma = Ecocardiograma(args)
    response = {
        "body": ecocardiograma.montar(),
        "statusCode": 200,
        "headers": {
            "Content-Type": "application/json"
        }
    }
    return response