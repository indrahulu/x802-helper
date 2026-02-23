# SOAP development Manual

Version: **2.0**

**2008.3**

---

## Contents

- 1. About SOAP SDK
- 2. SOAP SDK installation
  - 2.1 How to install
- 3. Description of the communication process
- 4. Operation described in detail
  - 4.1 Data Management
    - 4.1.1 User Information
      - 4.1.1.1 Get the user's information via user enrollment
      - 4.1.1.2 Write into the user's information
      - 4.1.1.3 Delete a user's information
      - 4.1.1.4 Get all user information
      - 4.1.1.5 Delete user passwords
      - 4.1.1.6 Delete all user information
    - 4.1.2 Fingerprints management
      - 4.1.2.1 Get information of user's Fingerprint template
      - 4.1.2.2 Write in the fingerprint template of user's information
      - 4.1.2.3 Delete users fingerprint template information
      - 4.1.2.4 Delete all users' fingerprint template information
    - 4.1.3 Records Management
      - 4.1.3.1 Get all information log
      - 4.1.3.2 Delete all log information
    - 4.1.4 Data Management System
      - 4.1.4.1 Update information
  - 4.2 Machine Settings
    - 4.2.1 Restart equipment
    - 4.2.2 Get machine parameters
    - 4.2.3 Get machines / terminal time
    - 4.2.4 Machine parameter settings
    - 4.2.5 Set machines / terminal time
- 5. FAQ
  - 5.1 How to create users in machine on-line
  - 5.2 How to get all users information
  - 5.3 Connecting with machines

---

## 1. About SOAP SDK

SOAP (Simple Object Access Protocol) is a lightweight protocol intended for exchanging structured information in a decentralized, distributed environment. SOAP uses XML technologies to define an extensible messaging framework, which provides a message construct that can be exchanged over a variety of underlying protocols decentralized, SOAP definite a mechanism which is used to transmits the orders and parameters between an HTTP client and server. SOAP has been designed to be independent of any operating system, programming language or the used object model in the server or client: except the HTTP transmission and other is unrelated. SOAP is simple. Client sent a request to the server, and calls the corresponding object, and then the server returns the results. This message is that XML format, and the news is packaged as one which accord with HTTP protocol. The work of SOAP has been adopted through the underlying structure of the Internet. You do not need any work; it is consistent with any router, firewall or proxy server.

SOAP includes four parts:

1. SOAP envelop, SOAP envelope structure has defined an whole framework that may express any content which the message contain, who process these contents, and these contents may be optional or necessary.
2. SOAP Encoding Rules , define a series of mechanisms that exchange data type of the application ;
3. SOAP RPC (the RPC representation), define an agreements that express remote procedure call and response;
4. SOAP binding, is used in the underlying agreement to exchange information.

Although these four parts belong to one part of SOAP and as a whole the definition, but their function is the intersection of each independent. In particular, envelopes and encoding rules are defined in different XML namespace; this allows a more simple definition.

Two main objective of SOAP is designed or simple and extensible. This means that there are some properties of traditional information systems or distributed object system, which will not be part of the SOAP standard. For example: (Distributed garbage collection), (Box carrying or batching of messages), Objects-by-reference (which requires distributed garbage collection), Activation (which requires objects - by-reference).

SOAP ,a very general protocol, is used in the stack of WEB services to transfer XML messaging, play a very important role in the Internet environment, realize that the system is loosely coupled, cross-platform, and the language has nothing to do with the specific Interface unrelated, but also to provide a reliable Web application to visit. "Software - Software dialogue" approach interchangeable, break the incompatible with the software applications, web sites and equipment between the state to achieve the "WEB-based seamless integration".

SOAP SDK is a tool to achieve data communication with the standalone fingerprint machine through XML protocol. Can be easily used in the standalone fingerprint machines for performance user information, fingerprints management, card record to download, the fingerprint machine settings.

Main features are:

1. download attendance records from the fingerprint machine
2. download, upload user information from the fingerprint information.
3. download information of the system setting.

---

## 2. SOAP SDK installation

### 2.1 How to install

Install the SoapSDK which Based on the Windows platform

1. Please download SOAPSDK3. 0 from Microsoft's Web site
2. 2. Run soapsdk.exe file, SoapSDK development kits will be installed on a computer.

---

## 3. Description of the communication process

The following three steps to complete create SOAP client application

1 - Assign and connect Web server.
2 - Prepare and send information.
3 - Read for returning information from service-.

**[Example]**

Sent orders to restart equipment to the server, XML format are as follows:

**[XML protocols]**

Request Xml:
```xml
<Restart>
  <ArgComKey xsi:type="xsd:integer">ComKey</ArgComKey>
</Restart>
```

Response Xml:
```xml
<RestartResponse>
  <Row>
    <Result>Succeed!</Result>
  </Row>
</RestartResponse>
```

VC++ source code as follows:

```cpp
// Define the pointer used to connect to the server with HTTP protocol
ISoapConnectorPtr Connector = NULL;
Connector.CreateInstance(__uuidof(HttpConnector30));
// Specify the URL of the device using the IP parameter
Connector->Property["EndPointURL"] = IP;
// Connect to the device
Connector->Connect();
// Prepare to send SOAP request
Connector->BeginMessage();
// Build the SOAP message and send it to the server

ISoapSerializerPtr Serializer = NULL;
Serializer.CreateInstance(__uuidof(SoapSerializer30));
// Begin sending the request using the MS SOAP Toolkit built-in serializer sequence
Serializer->Init(_variant_t((IUnknown*)Connector->InputStream));
// Begin processing the SOAP message
Serializer->StartEnvelope("", "", "");
// Start the body
Serializer->StartBody("");
// Process first-layer sub-elements; first parameter is the element name (GetUserInfo
// service command), second parameter is the URL
Serializer->StartElement("GetUserInfo", "http://192.168.1.201/Service/message/", "", "");
// Process second-layer elements; first parameter is the element name (ArgComKey),
// second parameter is the URL
Serializer->StartElement("ArgComKey", "http://192.168.1.201/Service/message/", "", "");
// Write element value
Serializer->WriteString(Com);
// End second-layer sub-element ArgComKey
Serializer->EndElement();
// Process second-layer sub-elements; first parameter is the element name (Arg),
// second parameter is the URL
Serializer->StartElement("Arg", "", "", "");
// Third-layer sub-element; first parameter is the element name (PIN - user number)
Serializer->StartElement("PIN", "", "", "");
// Write element value
Serializer->WriteString("All");
// End third-layer sub-element PIN
Serializer->EndElement();
// Third-layer sub-element; first parameter is the element name (FingerID -
// user fingerprint number)
Serializer->StartElement("FingerID", "", "", "");
// Write element value
Serializer->WriteString("All");
// End third-layer sub-element FingerID
Serializer->EndElement();
// End second-layer sub-element Arg
Serializer->EndElement();
// End first-layer sub-element GetUserInfo
Serializer->EndElement();
// Close the body
Serializer->EndBody();
// End the SOAP message
Serializer->EndEnvelope();
// Send the message to the server
Connector->EndMessage();
// If the return value is not null, receive the data
if (Connector->OutputStream != NULL)
{
    // Create SOAPReader object
    ISoapReaderPtr Reader = NULL;
    Reader.CreateInstance(__uuidof(SoapReader30));
    // Connect to output stream
    Reader->Load(_variant_t((IUnknown*)Connector->OutputStream), "");
    // Use the text attribute to get the element's attribute values
    Reader->RPCResult->text;
}
```

---

## 4. Operation described in detail

### 4.1 Data Management

**[Note common parameters]**

ComKey: Communication Password (password corresponding machine links, unless the local communication passwords and machine links passwords is consistent, data on the machines is able to sent to local, local can correctly receive it)

PIN: User ID (Registration).

### 4.1.1 User Information

#### 4.1.1.1 Get the user's information via user enrollment

**[Function]**

Retrieves user information by the user's registration number (PIN).

**[XML protocols]**

Request Xml:
```xml
<GetUserInfo>
  <ArgComKey xsi:type="xsd:integer">ComKey</ArgComKey>
  <Arg>
    <PIN xsi:type="xsd:integer">Job Number</PIN>
  </Arg>
</GetUserInfo>
```

Response Xml:
```xml
<GetUserInfoResponse>
  <Row>
    <PIN>XXXXX</PIN>
    <Name>XXXX</Name>
    <Password>XXX</Password>
    <Group>X</Group>
    <Privilege>X</Privilege>
    <Card>XXXX</Card>
    <PIN2>XXXX</PIN2>
    <TZ1>XXX</TZ1>
    <TZ2>XXX</TZ2>
    <TZ3>XXX</TZ3>
  </Row>
</GetUserInfoResponse>
```

**[Parameters]**

ComKey: Communication Password
PIN: User ID (Registration).

**[Return value]**

If successful, returns the user's information; otherwise returns null.

PIN: 5 station code is same with PIN2 code, nine station code is internal code.
Name: user name.
Password: user passwords.
Group: Group
Privilege: user privileges; 0, 1 ordinary users, administrators.
Card: Number
PIN2: User ID (Registration).
TZ1: TimeZone 1
TZ2: TimeZone 2
TZ3: TimeZone 3

#### 4.1.1.2 Write into the user's information

**[Function]**

Writes a user's personal information to the machine, equivalent to registering the user.

**[XML protocols]**

Request Xml:
```xml
<SetUserInfo>
  <ArgComKey xsi:type="xsd:integer">ComKey</ArgComKey>
  <Arg>
    <PIN>XXXXX</PIN>
    <Name>XXXX</Name>
    <Password>XXX</Password>
    <Group>X</Group>
    <Privilege>X</Privilege>
    <Card>XXXX</Card>
    <PIN2>XXXX</PIN2>
    <TZ1>XXX</TZ1>
    <TZ2>XXX</TZ2>
    <TZ3>XXX</TZ3>
  </Arg>
</SetUserInfo>
```

Response Xml:
```xml
<SetUserInfoResponse>
  <Row>
    <Result>Succeed!</Result>
  </Row>
</SetUserInfoResponse>
```

**[Parameters]**

ComKey: Communication Password
PIN: User ID (Registration).

**[Return value]**

If successful, return True; otherwise return False.

> **Note:** This function does not upload fingerprint templates. To upload fingerprint templates, use `SetUserTemplate`.

#### 4.1.1.3 Delete a user's information

**[Function]**

Deletes a specific user's record from the machine.

**[XML protocols]**

Request Xml:
```xml
<DeleteUser>
  <ArgComKey xsi:type="xsd:integer">ComKey</ArgComKey>
  <Arg>
    <PIN xsi:type="xsd:integer">Job Number</PIN>
  </Arg>
</DeleteUser>
```

Response Xml:
```xml
<DeleteUserResponse>
  <Row>
    <Result>Succeed!</Result>
  </Row>
</DeleteUserResponse>
```

**[Parameters]**

ComKey: Communication Password
PIN: User ID (Registration).

**[Return value]**

If successful, return True; otherwise return False.

#### 4.1.1.4 Get all user information

**[Function]**

Get all user information.

**[XML protocols]**

Request Xml:
```xml
<GetAllUserInfo>
  <ArgComKey xsi:type="xsd:integer">ComKey</ArgComKey>
</GetAllUserInfo>
```

Response Xml:
```xml
<GetAllUserInfoResponse>
  <Row>
    <PIN>XXXXX</PIN>
    <Name>XXXX</Name>
    <Password>XXX</Password>
    <Group>X</Group>
    <Privilege>X</Privilege>
    <Card>XXXX</Card>
    <PIN2>XXXX</PIN2>
    <TZ1>XXX</TZ1>
    <TZ2>XXX</TZ2>
    <TZ3>XXX</TZ3>
  </Row>
</GetAllUserInfoResponse>
```

**[Parameters]**

ComKey: Communication Password

**[Return value]**

If successful, returns all user information; otherwise returns null.

PIN: 5 station codes are same with PIN2 code, nine station codes is internal code.
Name: user name.
Password: user passwords.
Group: Group
Privilege: user privileges; 0, 1 ordinary users, administrators.
Card: Number
PIN2: User ID (Registration).
TZ1: TimeZone 1
TZ2: TimeZone 2
TZ3: TimeZone 3

#### 4.1.1.5 Delete user passwords

**[Function]**

Remove user passwords.

**[XML protocols]**

Request Xml:
```xml
<ClearUserPassword>
  <ArgComKey xsi:type="xsd:integer">ComKey</ArgComKey>
  <Arg>
    <PIN xsi:type="xsd:integer">Number</PIN>
  </Arg>
</ClearUserPassword>
```

Response Xml:
```xml
<ClearUserPasswordResponse>
  <Row>
    <Result>Succeed!</Result>
  </Row>
</ClearUserPasswordResponse>
```

**[Parameters]**

ComKey: Communication Password
PIN: User ID (Registration).

**[Return value]**

If successful, return True; otherwise return False.

#### 4.1.1.6 Delete all user information

**[Function]**

Delete all user information.

**[XML protocols]**

Request Xml:
```xml
<ClearData>
  <ArgComKey xsi:type="xsd:integer">ComKey</ArgComKey>
  <Arg>
    <Value xsi:type="xsd:integer">3</Value>
  </Arg>
</ClearData>
```

Response Xml:
```xml
<ClearDataResponse>
  <Row>
    <Result>Succeed!</Result>
  </Row>
</ClearDataResponse>
```

**[Parameters]**

ComKey: Communication Password
Value: Value operation

**[Return value]**

If successful, return True; otherwise return False.

### 4.1.2 Fingerprints management

#### 4.1.2.1 Get information of user's Fingerprint template

**[Function]**

Get a fingerprint template of user information by string form.

**[XML protocols]**

Request Xml:
```xml
<GetUserTemplate>
  <ArgComKey xsi:type="xsd:integer">ComKey</ArgComKey>
  <Arg>
    <PIN xsi:type="xsd:integer">Job Number</PIN>
    <FingerID xsi:type="xsd:integer">Finger Number</FingerID>
  </Arg>
</GetUserTemplate>
```

Response Xml:
```xml
<GetUserTemplateResponse>
  <Row>
    <PIN>XXXXX</PIN>
    <FingerID>XX</FingerID>
    <Size>XXX</Size>
    <Valid>X</Valid>
    <Template>XXXXXXXXXXXXXXXX....</Template>
  </Row>
</GetUserTemplateResponse>
```

**[Parameters]**

ComKey: Communication Password
PIN: User ID (Registration).
FingerID: Fingerprint number of the registered user.
Size: Fingerprint template size.
Template: Fingerprint template data.
Valid: Take effect

**[Return value]**

If successful, returns the fingerprint template data of the specified user; otherwise returns null.

#### 4.1.2.2 Write in the fingerprint template of user's information

**[Function]**

Uploads a user's fingerprint template to the machine in string form. The fingerprint template of the specified finger (FingerID) for the specified user (PIN) is written to the connected device.

**[XML protocols]**

Request Xml:
```xml
<SetUserTemplate>
  <ArgComKey xsi:type="xsd:integer">ComKey</ArgComKey>
  <Arg>
    <PIN>XXXXX</PIN>
    <FingerID>XX</FingerID>
    <Size>XXX</Size>
    <Valid>X</Valid>
    <Template>XXXXXXXXXXXXXXXX....</Template>
  </Arg>
</SetUserTemplate>
```

Response Xml:
```xml
<SetUserTemplateResponse>
  <Row>
    <Result>Succeed!</Result>
  </Row>
</SetUserTemplateResponse>
```

**[Parameters]**

ComKey: Communication Password
PIN: PIN of registered users.
FingerID: Fingerprint number of the registered user.
Size: Fingerprint template size.
Template: Fingerprint template data.
Valid: Take effect

**[Return value]**

If successful, return True; otherwise return False.

#### 4.1.2.3 Delete users fingerprint template information

**[Function]**

Delete fingerprint template of user's information.

**[XML protocols]**

Request Xml:
```xml
<DeleteTemplate>
  <ArgComKey xsi:type="xsd:integer">ComKey</ArgComKey>
  <Arg>
    <PIN xsi:type="xsd:integer">Job Number</PIN>
  </Arg>
</DeleteTemplate>
```

Response Xml:
```xml
<DeleteTemplateResponse>
  <Row>
    <Result>Succeed!</Result>
  </Row>
</DeleteTemplateResponse>
```

**[Parameters]**

ComKey: Communication Password
PIN: User ID (Registration).

**[Return value]**

If successful, return True; otherwise return False.

#### 4.1.2.4 Delete all users' fingerprint template information

**[Function]**

Delete all fingerprint template of user's information.

**[XML protocols]**

Request Xml:
```xml
<ClearData>
  <ArgComKey xsi:type="xsd:integer">ComKey</ArgComKey>
  <Arg>
    <Value xsi:type="xsd:integer">2</Value>
  </Arg>
</ClearData>
```

Response Xml:
```xml
<ClearDataResponse>
  <Row>
    <Result>Succeed!</Result>
  </Row>
</ClearDataResponse>
```

**[Parameters]**

ComKey: Communication Password
Value: Value operation

**[Return value]**

If successful, return True; otherwise return False.

### 4.1.3 Records Management

These records mainly include attendance record; these data can only be uploaded and is unable to be downloaded, read each record from the attendance machine.

#### 4.1.3.1 Get all information log

**[Function]**

Read out the attendance record from attendance machines.

**[XML protocols]**

Request Xml:
```xml
<GetAttLog>
  <ArgComKey xsi:type="xsd:integer">ComKey</ArgComKey>
  <Arg>
    <PIN xsi:type="xsd:integer">Job Number</PIN>
  </Arg>
</GetAttLog>
```

Response Xml:
```xml
<GetAttLogResponse>
  <Row>
    <PIN>XXXXX</PIN>
    <DateTime>YYYY-MM-DD HH:MM:SS</DateTime>
    <Verified>X</Verified>
    <Status>X</Status>
    <WorkCode>XXXXX</WorkCode>
  </Row>
</GetAttLogResponse>
```

**[Parameters]**

ComKey: Communication Password
PIN: User ID (Registration).

**[Return value]**

If successful, returns the attendance log records; otherwise returns null.

PIN: User ID (Registration).
DateTime: Date Time.
Verified: Authentication method.
Status: Attendance status.
WorkCode: work code.

#### 4.1.3.2 Delete all log information

**[Function]**

Delete all log information.

**[XML protocols]**

Request Xml:
```xml
<ClearData>
  <ArgComKey xsi:type="xsd:integer">ComKey</ArgComKey>
  <Arg>
    <Value xsi:type="xsd:integer">1</Value>
  </Arg>
</ClearData>
```

Response Xml:
```xml
<ClearDataResponse>
  <Row>
    <Result>Succeed!</Result>
  </Row>
</ClearDataResponse>
```

**[Parameters]**

ComKey: Communication Password
Value: Value operation

**[Return value]**

If successful, return True; otherwise return False.

### 4.1.4 Data Management System

#### 4.1.4.1 Update information

**[Function]**

Refresh data.

**[XML protocols]**

Request Xml:
```xml
<RefreshDB>
  <ArgComKey xsi:type="xsd:integer">ComKey</ArgComKey>
</RefreshDB>
```

Response Xml:
```xml
<RefreshDBResponse>
  <Row>
    <Result>Succeed!</Result>
  </Row>
</RefreshDBResponse>
```

**[Parameters]**

ComKey: Communication Password

**[Return value]**

If successful, return True; otherwise return False.

Note: This should be called after uploading user information or fingerprints to apply the changes and synchronize data.

### 4.2 Machine Settings

#### 4.2.1 Restart equipment

**[Function]**

Restart machines.

**[XML protocols]**

Request Xml:
```xml
<Restart>
  <ArgComKey xsi:type="xsd:integer">ComKey</ArgComKey>
</Restart>
```

Response Xml:
```xml
<RestartResponse>
  <Row>
    <Result>Succeed!</Result>
  </Row>
</RestartResponse>
```

**[Parameters]**

ComKey: Communication Password

**[Return value]**

If successful, return True; otherwise return False.

#### 4.2.2 Get machine parameters

**[Function]**

Get machine parameters.

**[XML protocols]**

Request Xml:
```xml
<GetOption>
  <ArgComKey xsi:type="xsd:integer">ComKey</ArgComKey>
  <Arg>
    <Name xsi:type="xsd:string">Option Item Name</Name>
  </Arg>
</GetOption>
```

Response Xml:
```xml
<GetOptionResponse>
  <Row>
    <Name>XXXX</Name>
    <Value>XXXX</Value>
  </Row>
</GetOptionResponse>
```

**[Parameters]**

ComKey: Communication Password
Name: parameter name.

**[Return value]**

If successful, returns the parameter name and value; otherwise returns null.

Name: parameter name.
Value: parameter values.

#### 4.2.3 Get machines / terminal time

**[Function]**

Get time of the machine / terminals.

**[XML protocols]**

Request Xml:
```xml
<GetDate>
  <ArgComKey xsi:type="xsd:integer">ComKey</ArgComKey>
</GetDate>
```

Response Xml:
```xml
<GetDateResponse>
  <Row>
    <Date>YYYY-MM-DD</Date>
    <Time>HH:MM:SS</Time>
  </Row>
</GetDateResponse>
```

**[Parameters]**

ComKey: Communication Password

**[Return value]**

If successful, returns the current date and time of the machine / terminals; otherwise returns null.

Date: Date
Time: Time.

#### 4.2.4 Machine parameter settings

**[Function]**

Machine parameter settings.

**[XML protocols]**

Request Xml:
```xml
<SetOption>
  <ArgComKey xsi:type="xsd:integer">ComKey</ArgComKey>
  <Arg>
    <Name xsi:type="xsd:string">Item Name</Name>
    <Value xsi:type="xsd:string">Item Value</Value>
  </Arg>
</SetOption>
```

Response Xml:
```xml
<SetOptionResponse>
  <Row>
    <Result>Succeed!</Result>
  </Row>
</SetOptionResponse>
```

**[Parameters]**

ComKey: Communication Password
Name: parameter name.
Value: parameter values.

**[Return value]**

If successful, return True; otherwise return False.

#### 4.2.5 Set machines / terminal time

**[Function]**

Set up the machine / terminals time.

**[XML protocols]**

Request Xml:
```xml
<SetDate>
  <ArgComKey xsi:type="xsd:integer">ComKey</ArgComKey>
  <Arg>
    <Date xsi:type="xsd:string">YYYY-MM-DD</Date>
    <Time xsi:type="xsd:string">HH:MM:SS</Time>
  </Arg>
</SetDate>
```

Response Xml:
```xml
<SetDateResponse>
  <Row>
    <Result>Succeed!</Result>
  </Row>
</SetDateResponse>
```

**[Parameters]**

ComKey: Communication Password
Date: Date
Time: Time.

**[Return value]**

If successful, return True; otherwise return False.

---

## 5. FAQ

### 5.1 How to create users in machine on-line

Use the `SetUserInfo` function to write user records into the machine, such as registration numbers, passwords, names, and other information.

### 5.2 How to get all users information

The `GetUserInfo` function can be used to retrieve a user's information. If fingerprint template data is also needed, use the `GetUserTemplate` function to get the fingerprint template in string form.

### 5.3 Connecting with machines

In the process of connecting to the machine, it can be treated as an independent PC on the network. Pay attention to the machine's IP address and ensure it is reachable from the client.
