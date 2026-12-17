const { test } = require("node:test");
const assert = require("node:assert/strict");
const workflow = require("../workflows/customer_enquiry.json");

const form = {
  customer_name: "Alex Smith",
  customer_email: "alex@example.com",
  site: "Adelaide CBD",
  enquiry: "Repair quote for a scratched bumper on a 2020 Mazda 3.",
  submittedAt: "2026-12-17T10:00:00Z"
};

const extracted = {
  vehicle_make: "Mazda",
  vehicle_model: "3",
  vehicle_year: 2020,
  damage_description: "Scratched bumper",
  repair_request: "Repair quote",
  request_type: "quote",
  preferred_appointment: null
};

// Retrieve a node from the exported workflow
function getNode(name) {
  const node = workflow.nodes.find(n => n.name === name);
  assert.ok(node, `Missing node: ${name}`);
  return node;
}

// Execute workflow JavaScript with mocked n8n variables
function runCode(name, input = {}, job = {}) {
  const lookup = nodeName => {
    const data = {
      "On form submission": form,
      "Store Repair Job": job
    };

    assert.ok(nodeName in data);
    return { first: () => ({ json: data[nodeName] }) };
  };

  const execute = new Function(
    "$json", "$", "$execution",
    getNode(name).parameters.jsCode
  );

  return execute(input, lookup, { id: "test-001" }).json;
}

test("Complete enquiries are ready for assessment", () => {
  const result = runCode("Validate Enquiry", {
    output: extracted
  });

  assert.equal(result.status, "pending_assessment");
  assert.deepEqual(result.missing_fields, []);
  assert.deepEqual(result.invalid_fields, []);
});

test("Incomplete enquiries require review", () => {
  const result = runCode("Validate Enquiry", {
    output: { ...extracted, vehicle_make: null }
  });

  assert.equal(result.status, "needs_review");
  assert.ok(result.missing_fields.includes("vehicle_make"));
});

test("Extraction failure never invents vehicle information", () => {
  const fallback = runCode("Handle Extraction Failure");

  assert.equal(fallback.extraction_failed, true);
  assert.equal(Object.keys(fallback.output).length, 7);

  assert.ok(
    Object.values(fallback.output).every(v => v === null)
  );
});

test("Extraction failure preserves the original enquiry", () => {
  const fallback = runCode("Handle Extraction Failure");
  const validated = runCode("Validate Enquiry", fallback);
  const record = runCode("Prepare Job Record", validated);

  assert.equal(record.status, "needs_review");
  assert.equal(record.original_enquiry, form.enquiry);
  assert.equal(record.customer_email, form.customer_email);

  assert.deepEqual(
    JSON.parse(record.invalid_fields),
    ["ai_extraction_failed"]
  );
});

test("Fallback draft contains the correct job reference", () => {
  const result = runCode("Generate Fallback Response", {}, {
    job_id: "AF-test-001",
    site: "Adelaide CBD"
  });

  assert.ok(result.text.includes("AF-test-001"));
  assert.ok(result.text.includes("Adelaide CBD"));
});

test("Retry settings and failure routes are configured", () => {
  for (const name of [
    "Extract Enquiry Details",
    "Draft Enquiry Response"
  ]) {
    const node = getNode(name);

    assert.equal(node.retryOnFail, true);
    assert.equal(node.waitBetweenTries, 2000);
    assert.equal(node.onError, "continueErrorOutput");
  }

  const links = (name, output) =>
    workflow.connections[name].main[output].map(c => c.node);

  assert.deepEqual(
    links("Extract Enquiry Details", 1),
    ["Handle Extraction Failure"]
  );

  assert.deepEqual(
    links("Handle Extraction Failure", 0),
    ["Validate Enquiry"]
  );

  assert.deepEqual(
    links("Extraction Failed?", 0),
    ["Generate Fallback Response"]
  );

  assert.deepEqual(
    links("Extraction Failed?", 1),
    ["Draft Enquiry Response"]
  );

  assert.deepEqual(
    links("Draft Enquiry Response", 1),
    ["Generate Fallback Response"]
  );

  assert.deepEqual(
    links("Generate Fallback Response", 0),
    ["Store Response Draft"]
  );
});