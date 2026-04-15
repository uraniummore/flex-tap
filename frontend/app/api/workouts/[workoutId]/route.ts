import { apiFetch } from "@/src/lib/api"
import { withErrorHandling } from "@/src/lib/route"

export const GET = withErrorHandling(
  async (_: Request, { params }: { params: { workoutId: string } }) => {
    const { workoutId } = await params
    return apiFetch(`/workouts/${workoutId}`, {
      headers: {
        "cache-control": "no-store",
      },
    })
  },
)

export const DELETE = withErrorHandling(
  async (_: Request, { params }: { params: { workoutId: string } }) => {
    const { workoutId } = await params
    await apiFetch(`/workouts/${workoutId}`, {
      method: "DELETE",
    })

    return { success: true }
  },
)

export const PUT = withErrorHandling(
  async (request: Request, { params }: { params: { workoutId: string } }) => {
    const { workoutId } = await params
    const body = await request.json()
    return apiFetch(`/workouts/${workoutId}`, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(body),
    })
  },
)
