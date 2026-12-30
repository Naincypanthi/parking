
import { useEffect, useState } from "react";
import api from "./api";

export default function App() {

  const [dashboard, setDashboard] = useState({});
  const [slots, setSlots] = useState([]);
  const [tickets, setTickets] = useState([]);

  const [form, setForm] = useState({
    owner_name: "",
    vehicle_number: "",
    vehicle_type: "2W"
  });

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const loadData = async () => {

    try {

      const [d, s, t] = await Promise.all([
        api.get("dashboard/"),
        api.get("slots/"),
        api.get("tickets/")
      ]);

      setDashboard(d.data);
      setSlots(s.data);
      setTickets(t.data);

    } catch (err) {

      setError(
        "Backend connection failed. Check Django server."
      );

    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const change = (e) => {

    setForm({
      ...form,
      [e.target.name]: e.target.value
    });

  };

  const addTicket = async (e) => {

    e.preventDefault();

    setMessage("");
    setError("");

    try {

      const response = await api.post("tickets/", form);

      setMessage(
        `Ticket generated: ${response.data.ticket_number} | Parking Spot: ${response.data.slot_number}`
      );

      setForm({
        owner_name: "",
        vehicle_number: "",
        vehicle_type: "2W"
      });

      await loadData();

    } catch (err) {

      const data = err.response?.data;

      setError(
        data?.error ||
        JSON.stringify(data || "Ticket creation failed.")
      );

    }

  };

  const checkout = async (id) => {

    setMessage("");
    setError("");

    try {

      const response = await api.post(
        `tickets/${id}/checkout/`
      );

      setMessage(
        `Checkout successful. Amount: ₹${response.data.ticket.amount}`
      );

      await loadData();

    } catch (err) {

      setError(
        err.response?.data?.error ||
        "Checkout failed."
      );

    }

  };

  const available = slots.filter(
    s => !s.is_occupied
  );

  const activeTickets = tickets.filter(
    t => t.is_active
  );

  return (

    <div className="app">

      <header>

        <div>
          <p className="eyebrow">SMART PARKING</p>

          <h1>Parking Management</h1>

          <p className="sub">
            Vehicle entry, automatic parking and checkout dashboard
          </p>
        </div>

        <button
          className="refresh"
          onClick={loadData}
        >
          ↻ Refresh
        </button>

      </header>


      <section className="stats">

        <Stat
          title="Total Slots"
          value={dashboard.total_slots ?? 0}
        />

        <Stat
          title="Available"
          value={dashboard.available_slots ?? 0}
        />

        <Stat
          title="Occupied"
          value={dashboard.occupied_slots ?? 0}
        />

        <Stat
          title="Active Tickets"
          value={dashboard.active_tickets ?? 0}
        />

        <Stat
          title="Revenue"
          value={`₹${dashboard.total_revenue ?? 0}`}
        />

      </section>


      {message && (
        <div className="notice success">
          {message}
        </div>
      )}

      {error && (
        <div className="notice error">
          {error}
        </div>
      )}


      <main className="columns">

        {/* Vehicle Entry */}

        <section className="panel">

          <h2>New Vehicle Entry</h2>

          <p className="muted">
            Enter vehicle details. Parking spot will be
            allocated automatically.
          </p>

          <form onSubmit={addTicket}>

            <label>Owner Name</label>

            <input
              name="owner_name"
              value={form.owner_name}
              onChange={change}
              placeholder="Enter owner name"
              required
            />


            <label>Vehicle Number</label>

            <input
              name="vehicle_number"
              value={form.vehicle_number}
              onChange={change}
              placeholder="MP04 AB 1234"
              required
            />


            <label>Vehicle Type</label>

            <select
              name="vehicle_type"
              value={form.vehicle_type}
              onChange={change}
            >

              <option value="2W">
                Two Wheeler (₹10/hour)
              </option>

              <option value="4W">
                Four Wheeler (₹20/hour)
              </option>

              <option value="HEAVY">
                Heavy Vehicle (₹40/hour)
              </option>

            </select>


            <button
              className="primary"
              disabled={!available.length}
            >
              Generate Parking Ticket
            </button>

            {!available.length && (
              <p className="muted">
                No available parking slots.
              </p>
            )}

          </form>

        </section>


        {/* Parking Slots */}

        <section className="panel">

          <h2>Parking Slots</h2>

          <p className="muted">
            Current parking availability
          </p>

          <div className="slot-grid">

            {slots.map(s => (

              <div
                className={`slot ${s.is_occupied ? "occupied" : "free"
                  }`}
                key={s.id}
              >

                <strong>{s.slot_number}</strong>

                <span>{s.slot_type}</span>

                <span>
                  {s.is_occupied ? "Occupied" : "Available"}
                </span>

              </div>

            ))}

            {!slots.length && (
              <p className="muted">
                No parking slots configured.
              </p>
            )}

          </div>

        </section>

      </main>


      {/* Active Tickets */}

      <section className="panel ticket-panel">

        <h2>Active Parking Tickets</h2>

        <div className="table-wrap">

          <table>

            <thead>

              <tr>
                <th>Ticket</th>
                <th>Owner</th>
                <th>Vehicle</th>
                <th>Type</th>
                <th>Spot</th>
                <th>Entry Time</th>
                <th>Action</th>
              </tr>

            </thead>


            <tbody>

              {activeTickets.map(t => (

                <tr key={t.id}>

                  <td>{t.ticket_number}</td>

                  <td>{t.owner_name}</td>

                  <td>{t.vehicle_number}</td>

                  <td>{t.vehicle_type_display}</td>

                  <td>{t.slot_number}</td>

                  <td>
                    {new Date(t.entry_time).toLocaleString()}
                  </td>

                  <td>

                    <button
                      className="checkout"
                      onClick={() => checkout(t.id)}
                    >
                      Checkout
                    </button>

                  </td>

                </tr>

              ))}


              {!activeTickets.length && (

                <tr>
                  <td colSpan="7" className="empty">
                    No active tickets
                  </td>
                </tr>

              )}

            </tbody>

          </table>

        </div>

      </section>


      <footer>
        Parking Ticketing Management System · Django + React + MySQL
      </footer>

    </div>

  );

}


function Stat({ title, value }) {

  return (

    <div className="stat">

      <span>{title}</span>

      <strong>{value}</strong>

    </div>

  );

}
