"use client"

import { Workout } from "../types"
import { DateTime } from "luxon"
import Link from "next/link"
import { useCallback, useContext, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react"
import { BASE_URL } from "../settings"

import { Button } from "@/components/ui/button"
import { Calendar } from "@/components/ui/calendar"
import { Field } from "@/components/ui/field"
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover"
import { ErrorContext } from "./context/ErrorProvider"

type WorkoutCardProps = {
  buttonClass: string
  workout: Workout
  handleDeleteWorkout: (workoutId: string) => void
}

const WorkoutCard = (props: WorkoutCardProps) => {
  const { buttonClass, handleDeleteWorkout } = props
  const { addError } = useContext(ErrorContext)
  const [workout, setWorkout] = useState<Workout>(props.workout)
  const [calendarOpen, setCalendarOpen] = useState<boolean>(false)
  const noteSaveTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null)
  const pendingNoteValueRef = useRef<string | null>(null)
  const saveAbortControllerRef = useRef<AbortController | null>(null)
  const latestSaveRequestIdRef = useRef(0)
  const workoutRef = useRef(workout)
  const textareaRef = useRef<HTMLTextAreaElement | null>(null)

  const cardClass =
    "bg-bgd text-font flex w-full max-w-[300px] flex-col items-center justify-between rounded-md py-4 gap-2"

  useEffect(() => {
    workoutRef.current = workout
  }, [workout])

  const autosizeTextarea = useCallback(() => {
    const textarea = textareaRef.current
    if (!textarea) return
    textarea.style.height = "auto"
    textarea.style.height = `${textarea.scrollHeight}px`
  }, [])

  useLayoutEffect(() => {
    autosizeTextarea()
  }, [autosizeTextarea, workout.note])

  const selectedDate = useMemo(() => {
    if (!workout.date) return undefined
    const date = DateTime.fromISO(workout.date, { zone: "utc" })
    return date.isValid ? date : undefined
  }, [workout.date])

  const saveChangesToServer = useCallback(
    async (updates: Partial<Workout>) => {
      const payload = { ...workoutRef.current, ...updates }
      const requestId = latestSaveRequestIdRef.current + 1
      latestSaveRequestIdRef.current = requestId

      saveAbortControllerRef.current?.abort()
      const controller = new AbortController()
      saveAbortControllerRef.current = controller

      try {
        const response = await fetch(`${BASE_URL}/api/workouts/${payload.id}`, {
          method: "PUT",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify(payload),
          signal: controller.signal,
        })

        if (!response.ok) {
          addError({
            title: "Failed to update workout",
            details: await response.text().catch(() => "Response text couldn't be read."),
          })
          return
        }

        const updatedWorkout = (await response.json()) as Workout
        if (requestId === latestSaveRequestIdRef.current) {
          setWorkout(updatedWorkout)
        }
      } catch (error) {
        if (error instanceof DOMException && error.name === "AbortError") {
          return
        }

        addError({
          title: "Failed to update workout",
          details: error instanceof Error ? error.message : "Unknown error",
        })
      }
    },
    [addError],
  )

  const flushPendingNoteSave = useCallback(() => {
    if (noteSaveTimeoutRef.current) {
      clearTimeout(noteSaveTimeoutRef.current)
      noteSaveTimeoutRef.current = null
    }

    if (pendingNoteValueRef.current !== null) {
      const pendingNote = pendingNoteValueRef.current
      pendingNoteValueRef.current = null
      void saveChangesToServer({ note: pendingNote })
    }
  }, [saveChangesToServer])

  useEffect(
    () => () => {
      flushPendingNoteSave()
      saveAbortControllerRef.current?.abort()
    },
    [flushPendingNoteSave],
  )

  const handleDateChange = async (date: Date | undefined) => {
    if (!date) return

    const newDate = DateTime.fromJSDate(date).setZone("utc", { keepLocalTime: true })
    const isoDate = newDate.toISO()
    if (!isoDate) return

    setWorkout(prevWorkout => ({ ...prevWorkout, date: isoDate }))
    await saveChangesToServer({ date: isoDate })
  }

  const handleNoteChange = (note: string) => {
    setWorkout(prevWorkout => ({ ...prevWorkout, note }))
    pendingNoteValueRef.current = note
    autosizeTextarea()

    if (noteSaveTimeoutRef.current) {
      clearTimeout(noteSaveTimeoutRef.current)
    }

    noteSaveTimeoutRef.current = setTimeout(() => {
      pendingNoteValueRef.current = null
      void saveChangesToServer({ note })
    }, 500)
  }

  return (
    <div className={cardClass}>
      <Field className="mx-auto w-44">
        <Popover open={calendarOpen} onOpenChange={setCalendarOpen}>
          <PopoverTrigger asChild>
            <Button
              variant="outline"
              id="date-picker-simple"
              className="hover:bg-bgd-dark/20 flex items-center justify-center border-none bg-transparent text-lg font-bold shadow-none outline-none"
              title="Change date"
            >
              {selectedDate ? selectedDate.toLocaleString(DateTime.DATE_MED) : "Pick a date"}
            </Button>
          </PopoverTrigger>
          <PopoverContent className="w-auto p-0" align="start">
            <Calendar
              mode="single"
              selected={selectedDate?.toJSDate()}
              onSelect={date => {
                void handleDateChange(date)
                setCalendarOpen(false)
              }}
              defaultMonth={selectedDate?.toJSDate()}
              required
            />
          </PopoverContent>
        </Popover>
      </Field>
      <textarea
        ref={textareaRef}
        className="focus:bg-bgd-dark/70 hover:bg-bgd-dark/20 text-md w-full max-w-[250px] cursor-pointer resize-none overflow-hidden rounded-sm text-center outline-none focus:text-white"
        name="note"
        value={workout.note || ""}
        placeholder="- - - - -"
        rows={1}
        onChange={e => handleNoteChange(e.target.value)}
        onBlur={flushPendingNoteSave}
      ></textarea>
      <div className="flex w-9/10 flex-row justify-between">
        <Link className={buttonClass} href={`/workouts/${workout.id}`}>
          View
        </Link>
        <button onClick={() => handleDeleteWorkout(workout.id)} className={buttonClass}>
          Delete
        </button>
      </div>
    </div>
  )
}

export default WorkoutCard
