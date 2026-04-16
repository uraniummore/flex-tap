"use client"

import { Workout } from "../types"
import { DateTime } from "luxon"
import Link from "next/link"
import { useContext, useMemo, useState, useRef } from "react"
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

  const noteRows = 5
  const serverRequestTimeoutRef = useRef<NodeJS.Timeout | undefined>(undefined)

  const cardClass =
    "bg-bgd text-font flex w-full max-w-[300px] flex-col items-center justify-between rounded-md py-4 gap-2"

  const selectedDate = useMemo(
    () => DateTime.fromISO(workout.date, { zone: "utc" }),
    [workout.date],
  )

  const saveChangesToServer = async (props: { isoDate?: string; note?: string }) => {
    const { isoDate, note } = props
    if (!!isoDate || !!note) {
      const dataToSend = {
        ...workout,
        date: isoDate ? isoDate : workout.date,
        note: note ? note : workout.note,
      }

      try {
        const response = await fetch(`${BASE_URL}/api/workouts/${workout.id}`, {
          method: "PUT",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify(dataToSend),
        })

        if (!response.ok) {
          addError({
            title: "Failed to update workout",
            details: await response.text().catch(() => "Response text couldn't be read."),
          })
        }

        setWorkout(await response.json())
      } catch (error) {
        addError({
          title: "Failed to update workout",
          details: error instanceof Error ? error.message : "Unknown error",
        })
      }
    }
  }

  const handleDateChange = async (date: Date) => {
    if (!date) return

    const newDate = DateTime.fromJSDate(date).setZone("utc", { keepLocalTime: true })
    const isoDate = newDate.toISO()

    if (!!isoDate) saveChangesToServer({ isoDate })
  }

  const handleNoteChange = (note: string) => {
    setWorkout({ ...workout, note })

    clearTimeout(serverRequestTimeoutRef.current)
    serverRequestTimeoutRef.current = setTimeout(() => {
      saveChangesToServer({ note })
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
              {selectedDate.toLocaleString(DateTime.DATE_MED)}
            </Button>
          </PopoverTrigger>
          <PopoverContent className="w-auto p-0" align="start">
            <Calendar
              mode="single"
              selected={selectedDate.toJSDate()}
              onSelect={props => {
                handleDateChange(props)
                setCalendarOpen(false)
              }}
              defaultMonth={selectedDate.toJSDate()}
              required
            />
          </PopoverContent>
        </Popover>
      </Field>
      <textarea
        className="focus:bg-bgd-dark/70 hover:bg-bgd-dark/20 text-md field-sizing-content w-full max-w-[250px] cursor-pointer resize-none rounded-sm text-center outline-none focus:text-white"
        name="note"
        value={workout.note || ""}
        placeholder="- - - - -"
        onSubmit={e => e.preventDefault()}
        onChange={e => handleNoteChange(e.target.value)}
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
