from kaggle.api.kaggle_api_extended import KaggleApi
from kagglesdk.kernels.types.kernels_api_service import ApiCancelKernelSessionRequest

api = KaggleApi()
api.authenticate()
request = ApiCancelKernelSessionRequest()
request.kernel_session_id = 3

with api.build_kaggle_client() as client:
    response = client.kernels.kernels_api_client.cancel_kernel_session(request)
    print(response.error_message or "Cancellation request sent for queued session 3.")
