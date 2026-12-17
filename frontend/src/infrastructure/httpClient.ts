export class ApiRequestError extends Error {
  public readonly statusCode: number;
  public readonly errorCode: string;

  public constructor(message: string, statusCode: number, errorCode = 'API_ERROR') {
    super(message);
    this.name = 'ApiRequestError';
    this.statusCode = statusCode;
    this.errorCode = errorCode;
  }
}

export interface HttpRequestConfig {
  readonly path: string;
  readonly method?: 'GET' | 'POST';
  readonly jsonBody?: unknown;
  readonly formDataBody?: FormData;
  readonly geminiApiKey?: string;
}

export async function performApiRequest<TResponse>(
  config: HttpRequestConfig,
  baseUrl = '',
): Promise<TResponse> {
  const headers = buildRequestHeaders(config);
  const body = resolveSerializedBody(config);
  const httpResponse = await fetch(`${baseUrl}${config.path}`, {
    method: config.method ?? 'GET',
    headers,
    body,
  });

  if (!httpResponse.ok) {
    throw await parseHttpError(httpResponse);
  }
  return (await httpResponse.json()) as TResponse;
}

function buildRequestHeaders(config: HttpRequestConfig): Record<string, string> {
  const headers: Record<string, string> = {};
  if (config.jsonBody !== undefined) {
    headers['Content-Type'] = 'application/json';
  }
  const trimmedKey = config.geminiApiKey?.trim();
  if (trimmedKey) {
    headers['X-Gemini-Api-Key'] = trimmedKey;
  }
  return headers;
}

function resolveSerializedBody(config: HttpRequestConfig): BodyInit | undefined {
  if (config.formDataBody !== undefined) {
    return config.formDataBody;
  }
  if (config.jsonBody !== undefined) {
    return JSON.stringify(config.jsonBody);
  }
  return undefined;
}

async function parseHttpError(httpResponse: Response): Promise<ApiRequestError> {
  try {
    const errorPayload = (await httpResponse.json()) as {
      detail?: unknown;
      error_code?: string;
    };
    const detailText = formatErrorDetail(errorPayload.detail, httpResponse.statusText);
    return new ApiRequestError(
      detailText,
      httpResponse.status,
      errorPayload.error_code ?? 'HTTP_ERROR',
    );
  } catch {
    return new ApiRequestError(
      `Error HTTP ${httpResponse.status}: ${httpResponse.statusText}`,
      httpResponse.status,
    );
  }
}

function formatErrorDetail(detail: unknown, fallbackMessage: string): string {
  if (typeof detail === 'string' && detail.trim().length > 0) {
    return detail;
  }
  if (Array.isArray(detail) && detail.length > 0) {
    const firstIssue = detail[0] as { msg?: string };
    if (typeof firstIssue.msg === 'string') {
      return firstIssue.msg;
    }
  }
  return fallbackMessage || "S'ha produït un error inesperat al servidor.";
}
