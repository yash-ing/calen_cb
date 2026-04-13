import client from './client';

export interface CalendarEventData {
  event_id: string;
  title: string;
  date: string;
  start_time: string;
  end_time: string;
  duration_minutes: number;
  timezone: string;
  description?: string;
  html_link?: string;
  color?: string;
}

export interface EventsByDate {
  [date: string]: {
    event_id: string;
    title: string;
    start_time: string;
    end_time: string;
    color?: string;
  }[];
}

export async function getEvents(params: {
  date?: string;
  start_date?: string;
  end_date?: string;
  timezone?: string;
}) {
  const { data } = await client.get<{ events: CalendarEventData[]; count: number }>(
    '/api/calendar/events',
    { params }
  );
  return data;
}

export async function getMonthEvents(year: number, month: number, timezone: string = 'Asia/Kolkata') {
  const { data } = await client.get<{
    year: number;
    month: number;
    events_by_date: EventsByDate;
  }>('/api/calendar/events/month', {
    params: { year, month, timezone },
  });
  return data;
}

export async function getFreeSlots(date: string, durationMinutes: number = 60, timezone: string = 'Asia/Kolkata') {
  const { data } = await client.get('/api/calendar/free-slots', {
    params: { date, duration_minutes: durationMinutes, timezone },
  });
  return data;
}
